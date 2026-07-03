import os
import json
import re
import urllib.request
from datetime import datetime
from bson import ObjectId
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


class MongoDBAgent:
    def __init__(self):
        uri = os.getenv("MONGODB_URI")
        db_name = os.getenv("MONGODB_DB", "myFirstDatabase")
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.client[db_name]
        self.client.admin.command("ping")
        print("MongoDB connected. Discovering schema...")
        self.schema_map = self._discover_schema()
        print(f"Schema discovered: {len(self.schema_map)} collections found.")

    # ── Schema Discovery ───────────────────────────────────────────────

    def _discover_schema(self) -> dict:
        schema_map = {}
        collections = self.db.list_collection_names()

        for col_name in collections:
            try:
                sample_docs = list(self.db[col_name].find({}).limit(2))
                if not sample_docs:
                    continue
                fields = self._extract_fields(sample_docs[0])
                count = self.db[col_name].estimated_document_count()
                schema_map[col_name] = {
                    "fields": fields,
                    "count": count
                }
            except Exception:
                continue

        return schema_map

    def _extract_fields(self, doc: dict, prefix: str = "", depth: int = 0) -> list:
        if depth > 2:
            return []
        fields = []
        for key, value in doc.items():
            if key == "_id":
                continue
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict) and depth < 2:
                fields.append(full_key)
                fields.extend(self._extract_fields(value, full_key, depth + 1))
            elif isinstance(value, list):
                fields.append(f"{full_key}: Array")
            elif isinstance(value, bool):
                fields.append(f"{full_key}: Boolean")
            elif isinstance(value, (int, float)):
                fields.append(f"{full_key}: Number")
            elif isinstance(value, datetime):
                fields.append(f"{full_key}: Date")
            elif isinstance(value, ObjectId):
                fields.append(f"{full_key}: ObjectId")
            else:
                fields.append(f"{full_key}: String")
        return fields

    def _build_schema_summary(self) -> str:
        lines = ["Available MongoDB Collections:\n"]
        for col_name, info in self.schema_map.items():
            lines.append(f"Collection: {col_name} ({info['count']} documents)")
            for field in info["fields"][:20]:
                lines.append(f"  - {field}")
            lines.append("")
        return "\n".join(lines)

    # ── Ollama ─────────────────────────────────────────────────────────

    def _ask_ollama(self, prompt: str) -> str:
        payload = json.dumps({
            "model": "llama3.2",
            "prompt": prompt,
            "stream": False
        }).encode("utf-8")
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))["response"]

    # ── Keyword hints — always use these collections for these topics ──

    COLLECTION_HINTS = {
        # Earnings — always use wallets
        "earn":             ["wallets"],
        "earning":          ["wallets"],
        "totalearning":     ["wallets"],
        "total earning":    ["wallets"],
        "income":           ["wallets"],
        "profit":           ["wallets"],
        "revenue":          ["wallets"],
        "balance":          ["wallets"],
        "withdrawal":       ["wallets"],
        "withdraw":         ["wallets"],
        "wallet":           ["wallets"],
        "rupee":            ["wallets"],
        "inr":              ["wallets"],
        "rs.":              ["wallets"],
        "rs ":              ["wallets"],
        "highest earning":  ["wallets"],
        "top earning":      ["wallets"],
        "most earning":     ["wallets"],
        # Transactions — useraudits
        "transact":         ["useraudits"],
        "platform fee":     ["useraudits"],
        "refund":           ["useraudits"],
        "dispute":          ["useraudits"],
        "payout":           ["useraudits"],
        "lead tier":        ["useraudits"],
        "lead score":       ["useraudits"],
        # Users
        "creator":          ["Users", "wallets"],
        "user":             ["Users"],
        "kyc":              ["Users"],
        "signup":           ["Users"],
        "register":         ["Users"],
        "email":            ["Users"],
        "phone":            ["Users"],
        "flagged":          ["Users"],
        "suspend":          ["Users"],
        "saas":             ["Users"],
        "affiliate":        ["Users"],
        "verified":         ["Users"],
        "global creator":   ["Users"],
    }

    def _pick_collections(self, question: str) -> list:
        question_lower = question.lower()

        # Check keyword hints first
        matched = []
        for keyword, collections in self.COLLECTION_HINTS.items():
            if keyword in question_lower:
                for col in collections:
                    if col in self.schema_map and col not in matched:
                        matched.append(col)

        if matched:
            return matched[:3]

        # Fallback: ask LLaMA
        collection_names = list(self.schema_map.keys())
        names_list = "\n".join([
            f"- {name} ({self.schema_map[name]['count']} docs)"
            for name in collection_names
        ])

        prompt = f"""You are a MongoDB expert. Given a user question, return ONLY the 1-3 most relevant collection names as a JSON array.

Collections:
{names_list}

Question: {question}

Return ONLY a JSON array like: ["CollectionName1"]
No explanation. Just the JSON array."""

        response = self._ask_ollama(prompt)
        match = re.search(r'\[.*?\]', response, re.DOTALL)
        if not match:
            return ["Users"]
        names = json.loads(match.group())
        valid = [n for n in names if n in self.schema_map]
        return valid if valid else ["Users"]

    # ── Step 2: Generate query from schema ─────────────────────────────

    def _generate_query(self, question: str, relevant_collections: list) -> dict:
        schema_context = ""
        for col_name in relevant_collections:
            info = self.schema_map[col_name]
            fields = "\n  ".join(info["fields"][:30])
            schema_context += f"\nCollection: {col_name}\nFields:\n  {fields}\n"

        prompt = f"""You are a MongoDB query generator. Generate a valid pymongo query as JSON.

{schema_context}

Important facts about the data:
- Creator EARNINGS are in collection "wallets", field "totalEarnings" (stored in rupees)
- "wallets" also has: withdrawableBalance, totalWithdrawals, totalRefundedAmount, totalSpending, amountOnHold
- "wallets.user" is the ObjectId reference to "Users._id"
- Creator identity is in collection "Users", field "isCreator: true"
- Transaction history is in "useraudits", field "totalAmountTransacted"
- All amounts are in rupees (INR)

Rules:
- Only use operations: find, count_documents, aggregate
- Never use insert, update, delete, drop
- For dates use ISO format: "2026-01-01T00:00:00"
- Return ONLY a valid JSON object — no explanation, no markdown

Output format:
{{
  "collection": "CollectionName",
  "operation": "count_documents | find | aggregate",
  "filter": {{}},
  "projection": {{}},
  "limit": 10,
  "pipeline": []
}}

Examples:
Q: How many creators are there?
A: {{"collection": "Users", "operation": "count_documents", "filter": {{"isCreator": true}}}}

Q: Show top 5 users by email
A: {{"collection": "Users", "operation": "find", "filter": {{}}, "projection": {{"Email": 1, "firstname": 1}}, "limit": 5}}

Q: Total earnings of all creators
A: {{"collection": "wallets", "operation": "aggregate", "pipeline": [{{"$group": {{"_id": null, "total": {{"$sum": "$totalEarnings"}}}}}}]}}

Q: How many creators have earning greater than 500 rupees
A: {{"collection": "wallets", "operation": "count_documents", "filter": {{"totalEarnings": {{"$gt": 500}}}}}}

Q: Which creator has highest earning
A: {{"collection": "wallets", "operation": "find", "filter": {{}}, "projection": {{"user": 1, "totalEarnings": 1, "withdrawableBalance": 1}}, "limit": 1, "sort": {{"totalEarnings": -1}}}}

Q: Show top 5 earners
A: {{"collection": "wallets", "operation": "find", "filter": {{}}, "projection": {{"user": 1, "totalEarnings": 1}}, "limit": 5, "sort": {{"totalEarnings": -1}}}}

Question: {question}
JSON:"""

        response = self._ask_ollama(prompt)
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if not match:
            raise ValueError("Could not generate a valid query. Try rephrasing.")
        return json.loads(match.group())

    # ── Step 3: Execute query ──────────────────────────────────────────

    def _clean_projection(self, projection: dict) -> dict:
        if not projection:
            return {}
        # Remove _id and __v exclusions when mixed with inclusions
        inclusions = {k: v for k, v in projection.items() if v == 1}
        exclusions = {k: v for k, v in projection.items() if v == 0}
        # MongoDB doesn't allow mixing include/exclude except for _id
        if inclusions and exclusions:
            # Keep only inclusions — safer
            return inclusions
        return projection

    def _execute(self, q: dict):
        col = self.db[q.get("collection", "Users")]
        op = q.get("operation", "find")

        if op == "count_documents":
            f = q.get("filter", {})
            result = col.count_documents(f)
            return result, f'db.{col.name}.count_documents({json.dumps(f, default=str)})'

        elif op == "find":
            f = q.get("filter", {})
            p = self._clean_projection(q.get("projection", {}))
            limit = min(int(q.get("limit", 10)), 50)
            sort = q.get("sort", {})
            cursor = col.find(f, p)
            if sort:
                cursor = cursor.sort(list(sort.items()))
            cursor = cursor.limit(limit)
            docs = [self._serialize(d) for d in cursor]
            return docs, f'db.{col.name}.find({json.dumps(f, default=str)}).sort({sort}).limit({limit})'

        elif op == "aggregate":
            pipeline = q.get("pipeline", [])
            docs = [self._serialize(d) for d in col.aggregate(pipeline)]
            return docs, f'db.{col.name}.aggregate(pipeline)'

        raise ValueError(f"Unknown operation: {op}")

    # ── Auto enrich wallet results with user details ───────────────────

    def _enrich_wallet_results(self, results: list) -> list:
        if not results or not isinstance(results, list):
            return results
        enriched = []
        for doc in results:
            if "user" in doc:
                try:
                    user_id = ObjectId(doc["user"]) if isinstance(doc["user"], str) else doc["user"]
                    user = self.db["Users"].find_one(
                        {"_id": user_id},
                        {"firstname": 1, "lastname": 1, "Email": 1, "isCreator": 1}
                    )
                    if user:
                        doc["creatorName"] = f"{user.get('firstname', '')} {user.get('lastname', '')}".strip()
                        doc["creatorEmail"] = user.get("Email", "")
                        doc["isCreator"] = user.get("isCreator", False)
                        del doc["user"]
                except Exception:
                    pass
            enriched.append(doc)
        return enriched

    # ── Step 4: Summarize results ──────────────────────────────────────

    def _summarize(self, question: str, results) -> str:
        if isinstance(results, int):
            preview = str(results)
        elif isinstance(results, list):
            preview = json.dumps(results[:3], indent=2) if results else "No results found"
        else:
            preview = str(results)

        prompt = f"""Answer the question in plain English in 1-3 sentences based on the results.

Question: {question}
Results: {preview}

Answer:"""
        return self._ask_ollama(prompt)

    # ── Serialize ──────────────────────────────────────────────────────

    def _serialize(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, dict):
            return {k: self._serialize(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self._serialize(i) for i in obj]
        return obj

    # ── Public API ─────────────────────────────────────────────────────

    def chat(self, question: str) -> dict:
        try:
            # Step 1: Pick relevant collections
            relevant = self._pick_collections(question)

            # Step 2: Generate query
            query_dict = self._generate_query(question, relevant)

            # Step 3: Execute
            results, query_str = self._execute(query_dict)

            # Step 3b: Enrich wallet results with creator name/email
            if isinstance(results, list) and query_dict.get("collection") == "wallets":
                results = self._enrich_wallet_results(results)

            # Step 4: Summarize
            answer = self._summarize(question, results)

            return {
                "answer": answer,
                "query": query_str,
                "collection": query_dict.get("collection", ""),
                "collections_searched": relevant,
                "results": results if isinstance(results, list) else [{"count": results}],
                "total": results if isinstance(results, int) else len(results)
            }

        except json.JSONDecodeError:
            return {"answer": "Could not parse query. Please rephrase.", "query": "", "collection": "", "collections_searched": [], "results": [], "total": 0}
        except Exception as e:
            return {"answer": f"Error: {str(e)}", "query": "", "collection": "", "collections_searched": [], "results": [], "total": 0}

    def get_overview(self) -> dict:
        try:
            earning_stats = list(self.db["wallets"].aggregate([
                {"$group": {"_id": None, "total": {"$sum": "$totalEarnings"}, "avg": {"$avg": "$totalEarnings"}}}
            ]))
            total_earnings = int(earning_stats[0]["total"]) if earning_stats else 0
            return {
                "total_collections": len(self.schema_map),
                "total_users": self.db["Users"].count_documents({}),
                "total_creators": self.db["Users"].count_documents({"isCreator": True}),
                "total_buyers": self.db["Users"].count_documents({"isBuyer": True}),
                "kyc_approved": self.db["Users"].count_documents({"kycApproved": True}),
                "flagged_users": self.db["Users"].count_documents({"flagged": True}),
                "total_earnings_inr": total_earnings,
            }
        except Exception as e:
            return {"error": str(e)}

    def get_collections(self) -> list:
        return [
            {"name": k, "count": v["count"], "fields": len(v["fields"])}
            for k, v in self.schema_map.items()
        ]
