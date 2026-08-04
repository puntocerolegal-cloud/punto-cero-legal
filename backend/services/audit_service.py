"""
Audit Log Service — Punto Cero Legal Enterprise.
Records critical actions for compliance, accountability, and activity timelines.
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from bson import ObjectId


AUDIT_ACTIONS = [
    "create", "update", "delete", "login", "logout",
    "password_change", "role_change", "permission_change",
    "export", "bulk_action", "approval", "rejection",
    "assignment", "status_change", "view",
]


class AuditService:

    @staticmethod
    async def log(
        db,
        *,
        firm_id: str,
        user_id: str,
        user_email: str,
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        changes: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> str:
        doc = {
            "firm_id": firm_id,
            "user_id": user_id,
            "user_email": user_email,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "changes": changes or {},
            "metadata": metadata or {},
            "ip_address": ip_address,
            "user_agent": user_agent,
            "timestamp": datetime.now(timezone.utc),
        }
        result = await db.audit_logs.insert_one(doc)
        return str(result.inserted_id)

    @staticmethod
    async def get_logs(
        db,
        *,
        firm_id: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        query: Dict[str, Any] = {"firm_id": firm_id}
        if resource_type:
            query["resource_type"] = resource_type
        if resource_id:
            query["resource_id"] = resource_id
        if user_id:
            query["user_id"] = user_id
        if action:
            query["action"] = action

        cursor = db.audit_logs.find(query).sort("timestamp", -1).skip(offset).limit(limit)
        results = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    @staticmethod
    async def get_activity_timeline(
        db,
        *,
        firm_id: str,
        entity_type: str,
        entity_id: str,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        query = {
            "firm_id": firm_id,
            "$or": [
                {"resource_type": entity_type, "resource_id": entity_id},
                {f"metadata.{entity_type}_id": entity_id},
            ],
        }
        cursor = db.audit_logs.find(query).sort("timestamp", -1).limit(limit)
        results = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    @staticmethod
    async def get_stats(db, *, firm_id: str) -> Dict[str, Any]:
        pipeline = [
            {"$match": {"firm_id": firm_id}},
            {"$facet": {
                "total": [{"$count": "count"}],
                "by_action": [
                    {"$group": {"_id": "$action", "count": {"$sum": 1}}},
                    {"$sort": {"count": -1}},
                ],
                "by_resource": [
                    {"$group": {"_id": "$resource_type", "count": {"$sum": 1}}},
                    {"$sort": {"count": -1}},
                ],
                "by_user": [
                    {"$group": {"_id": "$user_email", "count": {"$sum": 1}}},
                    {"$sort": {"count": -1}},
                    {"$limit": 10},
                ],
                "recent_24h": [
                    {"$match": {"timestamp": {"$gte": datetime.now(timezone.utc).replace(hour=0, minute=0, second=0)}}},
                    {"$count": "count"},
                ],
            }},
        ]
        result = await db.audit_logs.aggregate(pipeline).to_list(1)
        if not result:
            return {"total": 0, "by_action": [], "by_resource": [], "by_user": [], "recent_24h": 0}

        data = result[0]
        return {
            "total": data["total"][0]["count"] if data["total"] else 0,
            "by_action": [{"action": r["_id"], "count": r["count"]} for r in data["by_action"]],
            "by_resource": [{"resource": r["_id"], "count": r["count"]} for r in data["by_resource"]],
            "by_user": [{"email": r["_id"], "count": r["count"]} for r in data["by_user"]],
            "recent_24h": data["recent_24h"][0]["count"] if data["recent_24h"] else 0,
        }
