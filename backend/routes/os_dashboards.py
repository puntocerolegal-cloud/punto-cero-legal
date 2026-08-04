"""Endpoints dashboard para módulos OS sin rutas propias.

Provee dashboards consolidados para todos los módulos admin del Sistema OS.
"""
from fastapi import APIRouter, Depends, Query
from typing import Optional
from datetime import datetime

from routes.auth import get_current_user

router = APIRouter(tags=["OS Dashboards"])


async def get_db():
    from server import db
    return db


def _ser(doc):
    if not doc:
        return doc
    out = {**doc}
    if "_id" in out:
        out["_id"] = str(out["_id"])
    for k in ("created_at", "updated_at"):
        if isinstance(out.get(k), datetime):
            out[k] = out[k].isoformat()
    return out


# ═══ ROLES ═══

@router.get("/roles/dashboard")
async def roles_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    roles = await db.roles.find({}).to_list(100)
    roles = [_ser(r) for r in roles]
    users_with_roles = await db.users.count_documents({"role": {"$exists": True, "$ne": None}})
    return {
        "KPIS": {
            "totalRoles": len(roles),
            "usersWithRoles": users_with_roles,
            "customRoles": len([r for r in roles if r.get("custom")]),
            "systemRoles": len([r for r in roles if not r.get("custom")]),
        },
        "ROLES": roles,
    }


@router.get("/roles")
@router.get("/roles/")
async def list_roles(user=Depends(get_current_user), db=Depends(get_db)):
    roles = await db.roles.find({}).to_list(100)
    return [_ser(r) for r in roles]


# ═══ PERMISSIONS ═══

@router.get("/permissions/dashboard")
async def permissions_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    permissions = await db.permissions.find({}).to_list(500)
    permissions = [_ser(p) for p in permissions]
    modules = list(set(p.get("module", "general") for p in permissions))
    return {
        "KPIS": {
            "totalPermissions": len(permissions),
            "modules": len(modules),
            "activePermissions": len([p for p in permissions if p.get("active", True)]),
        },
        "PERMISSIONS": permissions,
        "MODULES": modules,
    }


@router.get("/permissions/matrix")
async def permissions_matrix(user=Depends(get_current_user), db=Depends(get_db)):
    roles = await db.roles.find({}).to_list(100)
    permissions = await db.permissions.find({}).to_list(500)
    matrix = []
    for role in roles:
        role_perms = role.get("permissions", [])
        matrix.append({
            "role": role.get("name", str(role.get("_id", ""))),
            "role_id": str(role.get("_id", "")),
            "permissions": role_perms,
        })
    return {
        "MATRIX": matrix,
        "ALL_PERMISSIONS": [_ser(p) for p in permissions],
        "ROLES": [_ser(r) for r in roles],
    }


# ═══ NOTIFICATIONS (Admin) ═══

@router.get("/notifications/dashboard")
async def notifications_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    total = await db.notifications.count_documents({})
    unread = await db.notifications.count_documents({"read": {"$ne": True}})
    all_notifs = await db.notifications.find({}).sort("created_at", -1).to_list(50)
    all_notifs = [_ser(n) for n in all_notifs]

    by_channel = {"platform": 0, "email": 0, "whatsapp": 0}
    notifications = []
    for nt in all_notifs:
        channel = nt.get("channel") or "platform"
        if channel not in by_channel:
            channel = "platform"
        by_channel[channel] += 1
        notifications.append({
            "id": nt.get("_id", ""),
            "title": nt.get("title", "Notificación"),
            "message": nt.get("message", ""),
            "channel": channel,
            "type": nt.get("type", "general"),
            "read": nt.get("read", False),
            "createdAt": nt.get("created_at", ""),
        })

    return {
        "KPIS": {
            "total": total,
            "unread": unread,
            "platform": by_channel["platform"],
            "email": by_channel["email"],
            "whatsapp": by_channel["whatsapp"],
        },
        "NOTIFICATIONS": notifications,
        "BY_CHANNEL": [
            {"label": "Plataforma", "value": by_channel["platform"], "color": "#3b82f6"},
            {"label": "Email", "value": by_channel["email"], "color": "#f97316"},
            {"label": "WhatsApp", "value": by_channel["whatsapp"], "color": "#10b981"},
        ],
    }


@router.get("/notifications")
@router.get("/notifications/")
async def list_notifications(user=Depends(get_current_user), db=Depends(get_db)):
    docs = await db.notifications.find({}).sort("created_at", -1).to_list(50)
    return [_ser(d) for d in docs]


# ═══ INVENTORY ═══

@router.get("/inventory/dashboard")
async def inventory_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    products = await db.inventory.find({}).to_list(200)
    products = [_ser(p) for p in products]
    total_value = sum(float(p.get("price", 0)) * int(p.get("quantity", 1)) for p in products)
    return {
        "KPIS": {
            "totalProducts": len(products),
            "totalValue": total_value,
            "activeProducts": len([p for p in products if p.get("status") != "inactive"]),
            "categories": len(set(p.get("category", "general") for p in products)),
        },
        "PRODUCTS": products,
    }


@router.get("/inventory/stats")
async def inventory_stats(user=Depends(get_current_user), db=Depends(get_db)):
    total = await db.inventory.count_documents({})
    return {"total": total}


@router.get("/inventory/products")
async def inventory_products(user=Depends(get_current_user), db=Depends(get_db)):
    products = await db.inventory.find({}).to_list(200)
    return [_ser(p) for p in products]


# ═══ ECOSYSTEM METRICS (Executive Dashboard + módulos) ═══

@router.get("/ecosystem/metrics")
async def ecosystem_metrics(user=Depends(get_current_user), db=Depends(get_db)):
    """Métricas consolidadas del ecosistema completo — una sola consulta."""
    from datetime import timedelta
    now = datetime.utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Users
    total_users = await db.users.count_documents({})
    active_users = await db.users.count_documents({"status": {"$in": ["ACTIVE", "active"]}})
    new_today = await db.users.count_documents({"created_at": {"$gte": today}})
    new_month = await db.users.count_documents({"created_at": {"$gte": month_start}})
    users_sample = await db.users.find({}).to_list(None)

    users_by_role = {}
    users_by_country = {}
    users_by_status = {}
    for u in users_sample:
        r = u.get("role", "none")
        users_by_role[r] = users_by_role.get(r, 0) + 1
        c = u.get("country") or "Sin país"
        users_by_country[c] = users_by_country.get(c, 0) + 1
        s = u.get("status", "unknown")
        users_by_status[s] = users_by_status.get(s, 0) + 1

    professionals = sum(v for k, v in users_by_role.items() if k in ("lawyer", "firm_lawyer", "firm_owner"))

    # Organizations (firms)
    total_firms = await db.firms.count_documents({})
    active_firms = await db.firms.count_documents({"status": {"$in": ["ACTIVE", "active", "Active"]}})

    # Cases
    total_cases = await db.cases.count_documents({})
    pending_cases = await db.cases.count_documents({"assignment_status": "sin_asignar"})
    active_cases = await db.cases.count_documents({"assignment_status": "asignado"})

    # Invoices / Revenue
    invoices = await db.invoices.find({}).to_list(None)
    total_invoices = len(invoices)
    paid_invoices = [i for i in invoices if i.get("status") == "paid"]
    overdue_invoices = [i for i in invoices if i.get("status") == "overdue"]
    total_revenue = sum(float(i.get("amount", 0)) for i in paid_invoices)
    pending_revenue = sum(float(i.get("amount", 0)) for i in invoices if i.get("status") in ("draft", "sent", "issued"))
    monthly_revenue = sum(
        float(i.get("amount", 0)) for i in paid_invoices
        if isinstance(i.get("created_at"), datetime) and i["created_at"] >= month_start
    )

    # Notifications
    total_notifications = await db.notifications.count_documents({})
    unread_notifications = await db.notifications.count_documents({"read": {"$ne": True}})

    # AI Usage
    ai_records = await db.ai_usage.find({}).to_list(None)
    total_tokens = sum(int(r.get("used", 0)) for r in ai_records)
    ai_conversations = len(ai_records)

    # Leads
    total_leads = await db.leads.count_documents({})
    converted_leads = await db.leads.count_documents({"status": "converted"})

    # Transactions (sales)
    transactions = await db.transactions.find({}).to_list(None)
    sales_today = [t for t in transactions if isinstance(t.get("created_at"), datetime) and t["created_at"] >= today]
    sales_month = [t for t in transactions if isinstance(t.get("created_at"), datetime) and t["created_at"] >= month_start]
    sales_today_amount = sum(float(t.get("amount_cop", 0) or t.get("amount_local", 0) or 0) for t in sales_today)
    sales_month_amount = sum(float(t.get("amount_cop", 0) or t.get("amount_local", 0) or 0) for t in sales_month)

    # Subscriptions (from OS collection or subscription patterns in users)
    subs = await db.subscriptions.find({}).to_list(None) if "subscriptions" in await db.list_collection_names() else []
    active_subs = [s for s in subs if s.get("status") in ("active", "ACTIVE")]
    trial_subs = [s for s in subs if s.get("status") in ("trial", "free_trial")]

    # MRR/ARR from subscriptions
    mrr = sum(float(s.get("monthlyAmount", 0) or s.get("amount", 0) or 0) for s in active_subs)
    arr = mrr * 12

    # Implementations
    total_implementations = await db.implementations.count_documents({}) if "implementations" in await db.list_collection_names() else 0

    # Partners/Agents
    total_partners = await db.partners.count_documents({}) if "partners" in await db.list_collection_names() else 0

    return {
        "users": {
            "total": total_users,
            "active": active_users,
            "newToday": new_today,
            "newMonth": new_month,
            "professionals": professionals,
            "byRole": users_by_role,
            "byCountry": dict(sorted(users_by_country.items(), key=lambda x: -x[1])[:10]),
            "byStatus": users_by_status,
        },
        "organizations": {
            "total": total_firms,
            "active": active_firms,
        },
        "cases": {
            "total": total_cases,
            "pending": pending_cases,
            "active": active_cases,
        },
        "revenue": {
            "totalRevenue": total_revenue,
            "pendingRevenue": pending_revenue,
            "monthlyRevenue": monthly_revenue,
            "totalInvoices": total_invoices,
            "paidInvoices": len(paid_invoices),
            "overdueInvoices": len(overdue_invoices),
            "salesToday": sales_today_amount,
            "salesMonth": sales_month_amount,
            "salesCountToday": len(sales_today),
            "salesCountMonth": len(sales_month),
            "mrr": mrr,
            "arr": arr,
        },
        "subscriptions": {
            "total": len(subs),
            "active": len(active_subs),
            "trial": len(trial_subs),
        },
        "notifications": {
            "total": total_notifications,
            "unread": unread_notifications,
        },
        "ai": {
            "totalTokens": total_tokens,
            "conversations": ai_conversations,
            "models": list(set(r.get("model", "unknown") for r in ai_records)),
        },
        "leads": {
            "total": total_leads,
            "converted": converted_leads,
        },
        "partners": {
            "total": total_partners,
        },
        "implementations": {
            "total": total_implementations,
        },
        "alerts": {
            "pendingCases": pending_cases,
            "overdueInvoices": len(overdue_invoices),
            "unreadNotifications": unread_notifications,
        },
    }


@router.get("/users/dashboard")
async def users_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    """Dashboard completo de usuarios para el módulo Usuarios del Admin."""
    from datetime import timedelta
    now = datetime.utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    all_users = await db.users.find(
        {}, {"password": 0, "hashed_password": 0, "password_hash": 0}
    ).sort("created_at", -1).to_list(500)

    total = len(all_users)
    active = sum(1 for u in all_users if u.get("status") in ("ACTIVE", "active"))
    suspended = sum(1 for u in all_users if u.get("status") in ("suspended", "SUSPENDED"))
    pending = sum(1 for u in all_users if u.get("status") in ("PENDING_VERIFICATION", "pending"))
    new_today = sum(1 for u in all_users if isinstance(u.get("created_at"), datetime) and u["created_at"] >= today)
    new_month = sum(1 for u in all_users if isinstance(u.get("created_at"), datetime) and u["created_at"] >= month_start)

    by_role = {}
    by_vertical = {}
    by_status = {}
    for u in all_users:
        r = u.get("role", "sin_rol")
        by_role[r] = by_role.get(r, 0) + 1
        verts = u.get("active_verticals") or [u.get("registration_source", "legal")]
        for v in (verts if isinstance(verts, list) else [verts]):
            by_vertical[v] = by_vertical.get(v, 0) + 1
        s = u.get("status", "unknown")
        by_status[s] = by_status.get(s, 0) + 1

    growth_pct = round((new_month / max(total - new_month, 1)) * 100, 1) if total else 0

    users_list = []
    for u in all_users:
        status_raw = u.get("status", "unknown")
        status_map = {"ACTIVE": "ACTIVO", "active": "ACTIVO", "suspended": "SUSPENDIDO",
                      "PENDING_VERIFICATION": "PENDIENTE", "pending": "PENDIENTE"}
        users_list.append({
            "_id": str(u.get("_id", "")),
            "name": u.get("full_name") or u.get("public_name") or u.get("email", ""),
            "email": u.get("email", ""),
            "role": u.get("role", "sin_rol"),
            "status": status_map.get(status_raw, "INACTIVO"),
            "vertical": (u.get("active_verticals") or ["legal"])[0] if isinstance(u.get("active_verticals"), list) else u.get("registration_source", "legal"),
            "organization": u.get("organization_id") or u.get("firm_id") or "—",
            "country": u.get("country", "—"),
            "createdAt": u["created_at"].isoformat() if isinstance(u.get("created_at"), datetime) else "—",
            "lastAccess": u["last_login"].isoformat() if isinstance(u.get("last_login"), datetime) else "—",
        })

    return {
        "KPIS": {
            "total": total,
            "active": active,
            "suspended": suspended,
            "pending": pending,
            "newUsers": new_month,
            "newToday": new_today,
            "monthlyGrowth": growth_pct,
        },
        "USERS": users_list,
        "OPERATIONS": {
            "newUsers": new_today,
            "pendingActivation": pending,
            "suspended": suspended,
            "inactive": total - active - suspended - pending,
        },
        "USERS_BY_ROLE": [{"label": k, "value": v} for k, v in sorted(by_role.items(), key=lambda x: -x[1])],
        "USERS_BY_VERTICAL": [{"label": k, "value": v} for k, v in sorted(by_vertical.items(), key=lambda x: -x[1])],
        "USERS_BY_STATUS": [
            {"label": "Activo", "value": active, "color": "#10b981"},
            {"label": "Pendiente", "value": pending, "color": "#f59e0b"},
            {"label": "Suspendido", "value": suspended, "color": "#ef4444"},
            {"label": "Inactivo", "value": total - active - suspended - pending, "color": "#64748b"},
        ],
        "MONTHLY_GROWTH": [{"label": "Este mes", "value": new_month}],
    }


@router.get("/ecosystem/users")
async def ecosystem_users(user=Depends(get_current_user), db=Depends(get_db)):
    """Lista de usuarios con métricas para el módulo Usuarios."""
    users = await db.users.find({}, {
        "password": 0, "hashed_password": 0, "password_hash": 0
    }).sort("created_at", -1).to_list(200)
    return [_ser(u) for u in users]


@router.get("/ecosystem/verticals")
async def ecosystem_verticals(user=Depends(get_current_user), db=Depends(get_db)):
    """Métricas por vertical basadas en usuarios registrados."""
    users = await db.users.find({}).to_list(None)
    by_vertical = {}
    for u in users:
        verts = u.get("active_verticals") or [u.get("registration_source", "legal")]
        for v in (verts if isinstance(verts, list) else [verts]):
            by_vertical[v] = by_vertical.get(v, 0) + 1
    return {
        "verticals": [{"key": k, "users": v} for k, v in sorted(by_vertical.items(), key=lambda x: -x[1])],
        "total": len(by_vertical),
    }


# ═══ VERTICALS DASHBOARD ═══

@router.get("/verticals/dashboard")
async def verticals_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    """Dashboard de verticales con datos reales de usuarios y organizaciones."""
    users = await db.users.find({}).to_list(None)
    firms = await db.firms.find({}).to_list(200)

    by_vertical = {}
    for u in users:
        verts = u.get("active_verticals") or [u.get("registration_source", "legal")]
        for v in (verts if isinstance(verts, list) else [verts]):
            by_vertical.setdefault(v, {"users": 0, "orgs": set(), "active": 0})
            by_vertical[v]["users"] += 1
            if u.get("status") in ("ACTIVE", "active"):
                by_vertical[v]["active"] += 1
            org = u.get("firm_id") or u.get("organization_id")
            if org:
                by_vertical[v]["orgs"].add(str(org))

    verticals = []
    for key, data in sorted(by_vertical.items(), key=lambda x: -x[1]["users"]):
        verticals.append({
            "_id": key,
            "name": key.replace("_", " ").title(),
            "key": key,
            "status": "ACTIVA" if data["active"] > 0 else "EN DESARROLLO",
            "users": data["users"],
            "activeUsers": data["active"],
            "organizations": len(data["orgs"]),
        })

    total_active = sum(1 for v in verticals if v["status"] == "ACTIVA")
    total_development = len(verticals) - total_active

    return {
        "KPIS": {
            "totalVerticals": len(verticals),
            "activeVerticals": total_active,
            "inDevelopment": total_development,
            "totalUsers": len(users),
            "totalOrganizations": len(firms),
        },
        "VERTICALS": verticals,
        "OPERATIONS": {
            "newVerticals": 0,
            "pendingApproval": 0,
            "implementing": total_development,
            "active": total_active,
        },
        "REVENUE_BY_VERTICAL": [{"label": v["name"], "value": v["users"] * 50000} for v in verticals[:6]],
        "ORGS_BY_VERTICAL": [{"label": v["name"], "value": v["organizations"]} for v in verticals[:6]],
        "GROWTH_BY_VERTICAL": [{"label": v["name"], "value": v["users"]} for v in verticals[:6]],
        "STATUS_DISTRIBUTION": [
            {"label": "Activa", "value": total_active, "color": "#10b981"},
            {"label": "En desarrollo", "value": total_development, "color": "#f59e0b"},
        ],
    }


# ═══ COMMERCIAL AI DASHBOARD ═══

@router.get("/commercial-ai/dashboard")
async def commercial_ai_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    """Dashboard de IA Comercial con datos reales de uso de AI."""
    ai_records = await db.ai_usage.find({}).sort("created_at", -1).to_list(100)
    total_tokens = sum(int(r.get("used", 0)) for r in ai_records)
    total_conversations = len(ai_records)
    models = list(set(r.get("model", "unknown") for r in ai_records))

    topics = {}
    for r in ai_records:
        topic = r.get("topic") or r.get("category") or "general"
        topics.setdefault(topic, {"count": 0, "tokens": 0})
        topics[topic]["count"] += 1
        topics[topic]["tokens"] += int(r.get("used", 0))

    faq = []
    for r in ai_records[:10]:
        faq.append({
            "id": str(r.get("_id", "")),
            "question": r.get("prompt", r.get("query", "Consulta IA"))[:100],
            "topic": r.get("topic") or "general",
            "tokens": int(r.get("used", 0)),
            "model": r.get("model", "unknown"),
            "date": r["created_at"].isoformat() if isinstance(r.get("created_at"), datetime) else "",
        })

    return {
        "KPIS": {
            "totalConversations": total_conversations,
            "totalTokens": total_tokens,
            "models": len(models),
            "avgTokensPerConversation": round(total_tokens / max(total_conversations, 1)),
            "activeModels": models,
        },
        "FAQ": faq,
        "TOPICS": [{"label": k, "value": v["count"], "tokens": v["tokens"]} for k, v in sorted(topics.items(), key=lambda x: -x[1]["count"])],
    }


# ═══ SUBSCRIPTION CENTER DASHBOARD ═══

@router.get("/subscription-center/dashboard")
async def subscription_center_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    """Dashboard del centro de suscripciones con datos reales."""
    collections = await db.list_collection_names()
    subs = await db.subscriptions.find({}).to_list(200) if "subscriptions" in collections else []
    invoices = await db.invoices.find({}).sort("created_at", -1).to_list(50)

    active_subs = [s for s in subs if s.get("status") in ("active", "ACTIVE")]
    trial_subs = [s for s in subs if s.get("status") in ("trial", "free_trial")]
    cancelled = [s for s in subs if s.get("status") in ("cancelled", "CANCELLED")]

    total_mrr = sum(float(s.get("monthlyAmount", 0) or s.get("amount", 0) or 0) for s in active_subs)

    history = []
    for s in subs[:20]:
        history.append({
            "id": str(s.get("_id", "")),
            "plan": s.get("plan", "professional"),
            "status": s.get("status", "unknown"),
            "amount": float(s.get("monthlyAmount", 0) or s.get("amount", 0) or 0),
            "startDate": s["created_at"].isoformat() if isinstance(s.get("created_at"), datetime) else "",
        })

    invoices_list = []
    for inv in invoices[:20]:
        invoices_list.append({
            "id": str(inv.get("_id", "")),
            "amount": float(inv.get("amount", 0)),
            "status": inv.get("status", "draft"),
            "date": inv["created_at"].isoformat() if isinstance(inv.get("created_at"), datetime) else "",
        })

    return {
        "KPIS": {
            "totalSubscriptions": len(subs),
            "active": len(active_subs),
            "trial": len(trial_subs),
            "cancelled": len(cancelled),
            "mrr": total_mrr,
            "arr": total_mrr * 12,
        },
        "HISTORY": history,
        "INVOICES": invoices_list,
        "BENEFITS": [
            {"plan": "starter", "features": ["1 usuario", "Casos básicos", "Email"]},
            {"plan": "professional", "features": ["5 usuarios", "IA básica", "Documentos", "Agenda"]},
            {"plan": "enterprise", "features": ["Ilimitado", "IA avanzada", "API", "Soporte premium"]},
        ],
    }


# ═══ SALES COMMAND CENTER DASHBOARD ═══

@router.get("/sales-command/dashboard")
async def sales_command_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    """Dashboard del centro de ventas con datos reales de leads, casos y transacciones."""
    from datetime import timedelta
    now = datetime.utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    leads = await db.leads.find({}).to_list(None)
    cases = await db.cases.find({}).to_list(None)
    invoices = await db.invoices.find({}).to_list(None)
    collections = await db.list_collection_names()
    transactions = await db.transactions.find({}).to_list(None) if "transactions" in collections else []

    total_leads = len(leads)
    converted_leads = sum(1 for l in leads if l.get("status") == "converted")
    conversion_rate = round((converted_leads / max(total_leads, 1)) * 100, 1)

    paid = [i for i in invoices if i.get("status") == "paid"]
    total_revenue = sum(float(i.get("amount", 0)) for i in paid)
    monthly_revenue = sum(
        float(i.get("amount", 0)) for i in paid
        if isinstance(i.get("created_at"), datetime) and i["created_at"] >= month_start
    )

    from bson import ObjectId as _OID
    lawyer_ids = {str(c.get("lawyer_id", "")) for c in cases if c.get("lawyer_id")}
    _lmap = {}
    for lid in lawyer_ids:
        if _OID.is_valid(lid):
            u = await db.users.find_one({"_id": _OID(lid)}, {"full_name": 1, "country": 1})
            if u:
                _lmap[lid] = u.get("full_name", "Sin nombre")

    by_country = {}
    by_vertical = {}
    by_agent = {}
    for c in cases:
        country = c.get("client_country") or "Sin país"
        by_country[country] = by_country.get(country, 0) + 1
        vert = c.get("legal_area") or c.get("vertical") or "legal"
        by_vertical[vert] = by_vertical.get(vert, 0) + 1
        agent = _lmap.get(str(c.get("lawyer_id", "")), "Sin asignar")
        by_agent[agent] = by_agent.get(agent, 0) + 1

    top_agents = sorted(by_agent.items(), key=lambda x: -x[1])[:10]
    top_countries = sorted(by_country.items(), key=lambda x: -x[1])[:10]
    top_verticals = sorted(by_vertical.items(), key=lambda x: -x[1])[:10]

    avg_ticket = total_revenue / max(len(paid), 1)

    pipeline = {
        "new": sum(1 for l in leads if l.get("status") in ("new", "NEW", None)),
        "contacted": sum(1 for l in leads if l.get("status") in ("contacted", "CONTACTED")),
        "qualified": sum(1 for l in leads if l.get("status") in ("qualified", "QUALIFIED")),
        "proposal": sum(1 for l in leads if l.get("status") in ("proposal", "PROPOSAL")),
        "converted": converted_leads,
    }

    return {
        "KPIS": {
            "totalLeads": total_leads,
            "convertedLeads": converted_leads,
            "conversionRate": conversion_rate,
            "totalRevenue": total_revenue,
            "monthlyRevenue": monthly_revenue,
            "avgTicket": avg_ticket,
            "totalCases": len(cases),
            "activeAgents": len([a for a, c in by_agent.items() if a != "Sin asignar"]),
        },
        "PIPELINE": pipeline,
        "BY_COUNTRY": [{"label": k, "value": v} for k, v in top_countries],
        "BY_VERTICAL": [{"label": k, "value": v} for k, v in top_verticals],
        "BY_AGENT": [{"label": k, "value": v} for k, v in top_agents],
        "TOP_AGENTS": [{"name": k, "cases": v, "revenue": v * avg_ticket} for k, v in top_agents],
        "TOP_COUNTRIES": [{"label": k, "value": v} for k, v in top_countries],
        "TOP_VERTICALS": [{"label": k, "value": v} for k, v in top_verticals],
        "OPERATIONS": {
            "newLeadsToday": sum(1 for l in leads if isinstance(l.get("created_at"), datetime) and l["created_at"] >= today),
            "pendingFollowup": sum(1 for l in leads if l.get("status") in ("contacted", "qualified")),
            "closingThisWeek": sum(1 for l in leads if l.get("status") == "proposal"),
            "overdueInvoices": sum(1 for i in invoices if i.get("status") == "overdue"),
        },
    }


# ═══ SALES ANALYTICS (consumido por SalesCommandCenter.jsx) ═══

@router.get("/sales-analytics/global-metrics")
async def sales_analytics_global(user=Depends(get_current_user), db=Depends(get_db)):
    """Métricas globales de ventas para el Sales Command Center."""
    now = datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    leads = await db.leads.find({}).to_list(None)
    cases = await db.cases.find({}).to_list(None)
    invoices = await db.invoices.find({}).to_list(None)
    firms = await db.firms.find({}).to_list(200)
    partners = await db.partners.find({}).to_list(200) if "partners" in await db.list_collection_names() else []
    referrals = await db.referrals.find({}).to_list(None) if "referrals" in await db.list_collection_names() else []

    paid = [i for i in invoices if i.get("status") == "paid"]
    total_revenue = sum(float(i.get("amount", 0)) for i in paid)
    leads_this_month = sum(1 for l in leads if isinstance(l.get("created_at"), datetime) and l["created_at"] >= month_start)
    converted = sum(1 for l in leads if l.get("status") == "converted")
    conversion = round((converted / max(len(leads), 1)) * 100, 1)

    pending_comm = sum(float(r.get("commission_amount", 0)) for r in referrals if r.get("status") in ("pending", None))
    paid_comm = sum(float(r.get("commission_amount", 0)) for r in referrals if r.get("status") == "paid")

    countries = set()
    for c in cases:
        if c.get("client_country"):
            countries.add(c["client_country"])

    return {"success": True, "data": {
        "active_agents": len(partners) + len([u for u in await db.users.find({"role": "socio_comercial"}).to_list(50)]),
        "total_leads": len(leads),
        "leads_this_month": leads_this_month,
        "cases_generated": len(cases),
        "closed_sales": len(paid),
        "global_conversion": conversion,
        "pending_commissions": pending_comm,
        "paid_commissions": paid_comm,
        "total_revenue": total_revenue,
        "active_organizations": len([f for f in firms if f.get("status") in ("ACTIVE", "active")]),
        "operative_countries": len(countries),
    }}


@router.get("/sales-analytics/top-agents")
async def sales_analytics_top_agents(limit: int = Query(5), user=Depends(get_current_user), db=Depends(get_db)):
    """Top agentes por rendimiento."""
    from bson import ObjectId
    cases = await db.cases.find({}).to_list(None)
    leads = await db.leads.find({}).to_list(None)
    referrals = await db.referrals.find({}).to_list(None) if "referrals" in await db.list_collection_names() else []

    lawyer_ids = set()
    for c in cases:
        lid = c.get("lawyer_id")
        if lid:
            lawyer_ids.add(str(lid))

    lawyer_map = {}
    for lid in lawyer_ids:
        if ObjectId.is_valid(lid):
            u = await db.users.find_one({"_id": ObjectId(lid)}, {"full_name": 1, "country": 1})
            if u:
                lawyer_map[lid] = {"name": u.get("full_name", "Sin nombre"), "country": u.get("country", "—")}


    by_agent = {}
    for c in cases:
        raw_lid = c.get("lawyer_id")
        if not raw_lid:
            continue
        lid = str(raw_lid)
        info = lawyer_map.get(lid)
        if not info:
            continue
        agent = info["name"]
        by_agent.setdefault(agent, {"leads": 0, "cases": 0, "commission": 0, "country": info["country"]})
        by_agent[agent]["cases"] += 1

    for l in leads:
        agent = l.get("assigned_to") or l.get("lawyer_name")
        if agent and agent in by_agent:
            by_agent[agent]["leads"] += 1

    for r in referrals:
        agent = r.get("referrer_name") or r.get("agent_name")
        if agent and agent in by_agent:
            by_agent[agent]["commission"] += float(r.get("commission_amount", 0))

    agents = sorted(by_agent.items(), key=lambda x: -x[1]["cases"])[:limit]
    result = []
    for name, data in agents:
        total_leads = max(data["leads"], data["cases"])
        result.append({
            "agent_id": name.replace(" ", "_").lower(),
            "agent_name": name,
            "country": data["country"],
            "leads": total_leads,
            "conversion_rate": round((data["cases"] / max(total_leads, 1)) * 100, 1),
            "commission_generated": data["commission"],
        })

    return {"success": True, "data": result}


@router.get("/sales-analytics/top-countries")
async def sales_analytics_top_countries(limit: int = Query(5), user=Depends(get_current_user), db=Depends(get_db)):
    """Top países por ventas."""
    cases = await db.cases.find({}).to_list(None)
    invoices = await db.invoices.find({"status": "paid"}).to_list(None)

    by_country = {}
    for c in cases:
        country = c.get("client_country") or "Sin país"
        by_country.setdefault(country, {"leads": 0, "sales": 0, "revenue": 0})
        by_country[country]["leads"] += 1

    for inv in invoices:
        country = inv.get("country") or inv.get("client_country") or "Colombia"
        if country in by_country:
            by_country[country]["sales"] += 1
            by_country[country]["revenue"] += float(inv.get("amount", 0))

    result = []
    for country, data in sorted(by_country.items(), key=lambda x: -x[1]["leads"])[:limit]:
        result.append({
            "country": country,
            "leads": data["leads"],
            "sales": data["sales"],
            "revenue": data["revenue"],
            "conversion_rate": round((data["sales"] / max(data["leads"], 1)) * 100, 1),
        })

    return {"success": True, "data": result}


@router.get("/sales-analytics/sales-funnel")
async def sales_analytics_funnel(user=Depends(get_current_user), db=Depends(get_db)):
    """Embudo de ventas basado en leads."""
    leads = await db.leads.find({}).to_list(None)
    total = max(len(leads), 1)

    stages = [
        ("Nuevo", sum(1 for l in leads if l.get("status") in ("new", "NEW", None))),
        ("Contactado", sum(1 for l in leads if l.get("status") in ("contacted", "CONTACTED"))),
        ("Calificado", sum(1 for l in leads if l.get("status") in ("qualified", "QUALIFIED"))),
        ("Propuesta", sum(1 for l in leads if l.get("status") in ("proposal", "PROPOSAL"))),
        ("Convertido", sum(1 for l in leads if l.get("status") in ("converted", "CONVERTED"))),
        ("Cerrado", sum(1 for l in leads if l.get("status") in ("closed", "won", "CLOSED"))),
    ]

    return {"success": True, "data": [
        {"stage": name, "count": count, "percentage": round((count / total) * 100, 1)}
        for name, count in stages
    ]}


@router.get("/sales-analytics/commission-summary")
async def sales_analytics_commissions(user=Depends(get_current_user), db=Depends(get_db)):
    """Resumen de comisiones."""
    collections = await db.list_collection_names()
    referrals = await db.referrals.find({}).to_list(None) if "referrals" in collections else []

    pending = [r for r in referrals if r.get("status") in ("pending", None)]
    approved = [r for r in referrals if r.get("status") == "approved"]
    paid = [r for r in referrals if r.get("status") == "paid"]

    return {"success": True, "data": {
        "pending": {"count": len(pending), "amount": sum(float(r.get("commission_amount", 0)) for r in pending)},
        "approved": {"count": len(approved), "amount": sum(float(r.get("commission_amount", 0)) for r in approved)},
        "paid": {"count": len(paid), "amount": sum(float(r.get("commission_amount", 0)) for r in paid)},
        "total": {"count": len(referrals), "amount": sum(float(r.get("commission_amount", 0)) for r in referrals)},
    }}


# ═══ SECURITY DASHBOARD ═══

@router.get("/security/dashboard")
async def security_dashboard(user=Depends(get_current_user), db=Depends(get_db)):
    """Dashboard de seguridad con indicadores reales del sistema."""
    from datetime import timedelta
    now = datetime.utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)

    all_users = await db.users.find({}).to_list(None)
    total_users = len(all_users)
    active_users = sum(1 for u in all_users if u.get("status") in ("ACTIVE", "active"))
    suspended_users = sum(1 for u in all_users if u.get("status") in ("suspended", "SUSPENDED", "blocked"))
    pending_users = sum(1 for u in all_users if u.get("status") in ("PENDING_VERIFICATION", "pending"))

    collections = await db.list_collection_names()

    login_attempts = await db.audit_logs.find(
        {"action": {"$in": ["login_failed", "login_suspicious", "login"]}, "created_at": {"$gte": week_ago}}
    ).to_list(200) if "audit_logs" in collections else []
    failed_logins = [a for a in login_attempts if a.get("action") == "login_failed"]
    suspicious_logins = [a for a in login_attempts if a.get("action") == "login_suspicious"]

    sessions_today = sum(
        1 for u in all_users
        if isinstance(u.get("last_login"), datetime) and u["last_login"] >= today
    )

    admin_users = [u for u in all_users if u.get("role") in ("admin_general", "admin", "super_admin")]
    firm_owners = [u for u in all_users if u.get("role") == "firm_owner"]

    recent_events = await db.audit_logs.find({}).sort("created_at", -1).to_list(20) if "audit_logs" in collections else []
    events_list = []
    for e in recent_events:
        events_list.append({
            "id": str(e.get("_id", "")),
            "action": e.get("action", "unknown"),
            "user": e.get("user", "sistema"),
            "module": e.get("module", "general"),
            "detail": e.get("detail", ""),
            "at": e["created_at"].isoformat() if isinstance(e.get("created_at"), datetime) else "",
        })

    return {
        "KPIS": {
            "totalUsers": total_users,
            "activeUsers": active_users,
            "blockedUsers": suspended_users,
            "pendingUsers": pending_users,
            "failedLogins7d": len(failed_logins),
            "suspiciousLogins7d": len(suspicious_logins),
            "sessionsToday": sessions_today,
            "adminUsers": len(admin_users),
            "firmOwners": len(firm_owners),
            "criticalPermissions": len(admin_users) + len(firm_owners),
        },
        "ALERTS": [
            *(
                [{"severity": "alert", "message": f"{suspended_users} usuario(s) bloqueado(s) en el sistema.", "count": suspended_users}]
                if suspended_users > 0 else []
            ),
            *(
                [{"severity": "warning", "message": f"{len(failed_logins)} intento(s) fallidos de login en 7 días.", "count": len(failed_logins)}]
                if len(failed_logins) > 0 else []
            ),
            *(
                [{"severity": "alert", "message": f"{len(suspicious_logins)} login(s) sospechoso(s) detectado(s).", "count": len(suspicious_logins)}]
                if len(suspicious_logins) > 0 else []
            ),
            *(
                [{"severity": "info", "message": f"{sessions_today} sesión(es) activa(s) hoy.", "count": sessions_today}]
                if sessions_today > 0 else []
            ),
        ],
        "EVENTS": events_list,
        "ACCESS_SUMMARY": {
            "admins": len(admin_users),
            "firmOwners": len(firm_owners),
            "lawyers": sum(1 for u in all_users if u.get("role") in ("lawyer", "firm_lawyer")),
            "clients": sum(1 for u in all_users if u.get("role") == "client"),
            "agents": sum(1 for u in all_users if u.get("role") == "socio_comercial"),
        },
        "STATUS_DISTRIBUTION": [
            {"label": "Activos", "value": active_users, "color": "#10b981"},
            {"label": "Pendientes", "value": pending_users, "color": "#f59e0b"},
            {"label": "Bloqueados", "value": suspended_users, "color": "#ef4444"},
            {"label": "Inactivos", "value": total_users - active_users - pending_users - suspended_users, "color": "#64748b"},
        ],
    }


@router.get("/sales-analytics/alerts")
async def sales_analytics_alerts(user=Depends(get_current_user), db=Depends(get_db)):
    """Alertas del centro de ventas."""
    now = datetime.utcnow()
    overdue = await db.invoices.count_documents({"status": "overdue"})
    pending_cases = await db.cases.count_documents({"assignment_status": "sin_asignar"})
    stale_leads = await db.leads.count_documents({"status": {"$in": ["new", "NEW", None]}})

    alerts = []
    if overdue > 0:
        alerts.append({"severity": "alert", "message": f"{overdue} factura(s) vencida(s) requieren atención inmediata."})
    if pending_cases > 5:
        alerts.append({"severity": "warning", "message": f"{pending_cases} caso(s) sin asignar en la cola."})
    if stale_leads > 3:
        alerts.append({"severity": "warning", "message": f"{stale_leads} lead(s) sin contactar."})

    return {"success": True, "data": alerts}
