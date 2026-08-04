from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime, date
from bson import ObjectId
from typing import Optional

from utils.responses import OrgError


# ═══ Module-level functions required by routes/billing.py ═══

RECEIVABLE_STATES = {"issued", "overdue"}


def _tenant_filter(ctx: dict, extra: Optional[dict] = None) -> dict:
    q = dict(extra or {})
    tid = ctx.get("tenant_id")
    if tid:
        q["$or"] = [{"tenantId": str(tid)}, {"organization_id": str(tid)}]
    elif not ctx.get("is_super_admin"):
        raise OrgError(400, "Operación sin tenant")
    return q


def _serialize(doc: dict) -> dict:
    if not doc:
        return doc
    out = {**doc}
    if "_id" in out:
        out["_id"] = str(out["_id"])
    for k in ("created_at", "updated_at", "issued_at", "paid_at"):
        if isinstance(out.get(k), datetime):
            out[k] = out[k].isoformat()
    return out


def _sum(docs, field="amount", predicate=None):
    return sum(float(d.get(field, 0)) for d in docs if (predicate is None or predicate(d)))


async def get_invoices(db, ctx, status=None, source=None):
    q = _tenant_filter(ctx)
    if status:
        q["status"] = status
    if source:
        q["source"] = source
    docs = await db.invoices.find(q).sort("created_at", -1).to_list(200)
    return [_serialize(d) for d in docs]


async def get_invoice(db, ctx, invoice_id):
    oid = ObjectId(invoice_id) if ObjectId.is_valid(invoice_id) else invoice_id
    doc = await db.invoices.find_one({**_tenant_filter(ctx), "_id": oid})
    if not doc:
        raise OrgError(404, "Factura no encontrada")
    return _serialize(doc)


async def get_dashboard(db, ctx):
    invoices = await get_invoices(db, ctx)
    total = len(invoices)
    paid = [i for i in invoices if i.get("status") == "paid"]
    overdue = [i for i in invoices if i.get("status") == "overdue"]
    issued = [i for i in invoices if i.get("status") == "issued"]

    total_billed = _sum(invoices, "amount")
    accounts_receivable = _sum([i for i in invoices if i.get("status") in RECEIVABLE_STATES], "amount")
    monthly_collection = _sum(paid, "amount")

    aging = {"0-30": 0, "31-60": 0, "60+": 0}
    now = datetime.utcnow()
    for inv in invoices:
        if inv.get("status") not in RECEIVABLE_STATES:
            continue
        created = inv.get("created_at")
        if isinstance(created, str):
            try:
                created = datetime.fromisoformat(created)
            except Exception:
                continue
        if not created:
            continue
        days = (now - created).days
        if days <= 30:
            aging["0-30"] += float(inv.get("amount", 0))
        elif days <= 60:
            aging["31-60"] += float(inv.get("amount", 0))
        else:
            aging["60+"] += float(inv.get("amount", 0))

    return {
        "KPIS": {
            "totalBilled": total_billed,
            "issued": len(issued),
            "paid": len(paid),
            "overdue": len(overdue),
            "accountsReceivable": accounts_receivable,
            "monthlyCollection": monthly_collection,
        },
        "INVOICES": invoices,
        "metrics": {
            "accountsReceivable": accounts_receivable,
            "agingBuckets": aging,
            "totalRevenue": total_billed,
            "monthlyRevenue": monthly_collection,
            "averageTicket": total_billed / total if total else 0,
        },
    }


async def create_invoice(db, ctx, payload):
    now = datetime.utcnow()
    doc = {
        "tenantId": str(ctx.get("tenant_id") or ""),
        "amount": payload.amount,
        "currency": getattr(payload, "currency", "COP"),
        "status": "draft",
        "description": getattr(payload, "description", ""),
        "source": getattr(payload, "source", "manual"),
        "created_at": now,
        "updated_at": now,
    }
    res = await db.invoices.insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize(doc)


async def update_invoice(db, ctx, invoice_id, payload):
    oid = ObjectId(invoice_id) if ObjectId.is_valid(invoice_id) else invoice_id
    updates = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
    updates["updated_at"] = datetime.utcnow()
    res = await db.invoices.update_one({**_tenant_filter(ctx), "_id": oid}, {"$set": updates})
    if res.matched_count == 0:
        raise OrgError(404, "Factura no encontrada")
    return _serialize(await db.invoices.find_one({"_id": oid}))


async def delete_invoice(db, ctx, invoice_id):
    oid = ObjectId(invoice_id) if ObjectId.is_valid(invoice_id) else invoice_id
    res = await db.invoices.delete_one({**_tenant_filter(ctx), "_id": oid})
    if res.deleted_count == 0:
        raise OrgError(404, "Factura no encontrada")


async def pay_invoice(db, ctx, invoice_id, payment_method=None, paid_date=None):
    oid = ObjectId(invoice_id) if ObjectId.is_valid(invoice_id) else invoice_id
    doc = await db.invoices.find_one({**_tenant_filter(ctx), "_id": oid})
    if not doc:
        raise OrgError(404, "Factura no encontrada")
    updates = {"status": "paid", "paid_at": datetime.utcnow(), "updated_at": datetime.utcnow()}
    if payment_method:
        updates["payment_method"] = payment_method
    await db.invoices.update_one({"_id": oid}, {"$set": updates})
    return _serialize(await db.invoices.find_one({"_id": oid}))

class BillingService:
    """Service for managing billing and invoices."""

    @staticmethod
    async def get_firm_billing_summary(
        db: AsyncIOMotorDatabase,
        organization_id: str,
    ) -> dict:
        """FASE 11.3: Get billing summary for a firm."""
        # Get commissions for this firm
        commissions = await db.commissions.find({
            "organization_id": organization_id
        }).to_list(None)
        
        total_revenue = sum(c.get("amount", 0) for c in commissions)
        commissions_paid = sum(c.get("amount", 0) for c in commissions if c.get("status") == "paid")
        commissions_pending = sum(c.get("amount", 0) for c in commissions if c.get("status") == "pending")
        
        # Get invoices for this firm
        invoices = await db.invoices.find({
            "organization_id": organization_id
        }).to_list(None)
        
        invoices_paid = sum(i.get("amount", 0) for i in invoices if i.get("status") == "paid")
        invoices_pending = sum(i.get("amount", 0) for i in invoices if i.get("status") in ["draft", "issued"])
        
        # Calculate net balance
        net_balance = total_revenue - (commissions_paid + invoices_paid)
        
        # Monthly breakdown
        monthly_revenue = {}
        for commission in commissions:
            created_at = commission.get("created_at")
            if created_at:
                month = created_at.strftime("%Y-%m")
                if month not in monthly_revenue:
                    monthly_revenue[month] = 0
                monthly_revenue[month] += commission.get("amount", 0)
        
        return {
            "total_revenue": total_revenue,
            "commissions_paid": commissions_paid,
            "commissions_pending": commissions_pending,
            "invoices_paid": invoices_paid,
            "invoices_pending": invoices_pending,
            "net_balance": net_balance,
            "monthly_revenue": monthly_revenue,
            "commission_count": len(commissions),
            "invoice_count": len(invoices),
        }

    @staticmethod
    async def create_invoice(
        db: AsyncIOMotorDatabase,
        organization_id: str,
        amount: float,
        period: str,
        currency: str = "USD",
        description: Optional[str] = None,
    ) -> dict:
        """FASE 11.4: Create an invoice for a firm."""
        invoice = {
            "organization_id": organization_id,
            "amount": amount,
            "currency": currency,
            "status": "draft",
            "period": period,
            "description": description or f"Invoice for {period}",
            "created_at": datetime.utcnow(),
            "issued_at": None,
            "paid_at": None,
            "updated_at": datetime.utcnow(),
            "payment_method": None,
            "transaction_reference": None,
        }
        
        result = await db.invoices.insert_one(invoice)
        invoice["_id"] = str(result.inserted_id)
        return invoice

    @staticmethod
    async def issue_invoice(
        db: AsyncIOMotorDatabase,
        invoice_id: str,
    ) -> dict:
        """Change invoice status from draft to issued."""
        result = await db.invoices.find_one_and_update(
            {"_id": ObjectId(invoice_id)},
            {"$set": {
                "status": "issued",
                "issued_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            }},
            return_document=True
        )
        
        if result:
            result["_id"] = str(result["_id"])
        return result

    @staticmethod
    async def pay_invoice(
        db: AsyncIOMotorDatabase,
        invoice_id: str,
        payment_method: str = "bank_transfer",
        transaction_reference: Optional[str] = None,
    ) -> dict:
        """Mark invoice as paid."""
        invoice = await db.invoices.find_one({"_id": ObjectId(invoice_id)})
        if not invoice:
            raise ValueError("Invoice not found")
        
        if invoice.get("status") == "paid":
            raise ValueError("Invoice already paid")
        
        result = await db.invoices.find_one_and_update(
            {"_id": ObjectId(invoice_id)},
            {"$set": {
                "status": "paid",
                "paid_at": datetime.utcnow(),
                "payment_method": payment_method,
                "transaction_reference": transaction_reference or f"INV-{invoice_id[:12]}-{int(datetime.utcnow().timestamp())}",
                "updated_at": datetime.utcnow(),
            }},
            return_document=True
        )
        
        if result:
            result["_id"] = str(result["_id"])
        return result

    @staticmethod
    async def get_firm_invoices(
        db: AsyncIOMotorDatabase,
        organization_id: str,
        status: Optional[str] = None,
    ) -> list:
        """Get invoices for a firm."""
        query = {"organization_id": organization_id}
        if status:
            query["status"] = status
        
        invoices = await db.invoices.find(query).sort("created_at", -1).to_list(None)
        for i in invoices:
            i["_id"] = str(i["_id"])
        return invoices

    @staticmethod
    async def auto_generate_invoices(
        db: AsyncIOMotorDatabase,
        organization_id: str,
        period: str,
    ) -> dict:
        """FASE 11.4: Auto-generate invoice from commissions in a period."""
        # Get commissions for this period
        year, month = period.split("-")
        commissions = await db.commissions.find({
            "organization_id": organization_id,
            "created_at": {
                "$gte": datetime(int(year), int(month), 1),
                "$lt": datetime(int(year), int(month) + 1 if int(month) < 12 else 1, 1 if int(month) < 12 else 1)
            }
        }).to_list(None)
        
        total_amount = sum(c.get("amount", 0) for c in commissions)
        
        # Create invoice
        invoice = await BillingService.create_invoice(
            db,
            organization_id,
            total_amount,
            period,
            description=f"Invoice for commissions in {period}"
        )
        
        return invoice

    @staticmethod
    async def get_global_billing_summary(
        db: AsyncIOMotorDatabase,
    ) -> dict:
        """FASE 11.6: Get global billing summary for Admin OS."""
        # Get all commissions
        all_commissions = await db.commissions.find({}).to_list(None)
        
        global_revenue = sum(c.get("amount", 0) for c in all_commissions)
        global_paid = sum(c.get("amount", 0) for c in all_commissions if c.get("status") == "paid")
        global_pending = sum(c.get("amount", 0) for c in all_commissions if c.get("status") == "pending")
        
        # Revenue by firm
        revenue_by_firm = {}
        for commission in all_commissions:
            org_id = commission.get("organization_id")
            if org_id:
                if org_id not in revenue_by_firm:
                    revenue_by_firm[org_id] = 0
                revenue_by_firm[org_id] += commission.get("amount", 0)
        
        # Revenue by agent
        revenue_by_agent = {}
        for commission in all_commissions:
            agent_id = commission.get("agent_id")
            if agent_id:
                if agent_id not in revenue_by_agent:
                    revenue_by_agent[agent_id] = 0
                revenue_by_agent[agent_id] += commission.get("amount", 0)
        
        return {
            "global_revenue": global_revenue,
            "global_paid": global_paid,
            "global_pending": global_pending,
            "revenue_by_firm": revenue_by_firm,
            "revenue_by_agent": revenue_by_agent,
        }
