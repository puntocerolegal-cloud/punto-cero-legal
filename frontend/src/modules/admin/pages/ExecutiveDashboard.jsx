import React, { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  DollarSign, TrendingUp, Handshake, AlertTriangle, Users, CheckCircle2,
  Clock, RefreshCw, Building2, Bell, Bot, Globe, Rocket, CreditCard,
  Receipt, UserPlus, BarChart3, Layers, ShieldCheck, Wifi, WifiOff,
  Database, Mail, Activity, Server, Zap,
} from "lucide-react";
import { MetricCard, StatusBadge } from "@/shared/components";
import { CasesChart } from "@/shared/charts";
import { OperationsCenter } from "../components/OperationsCenter";
import { ConnectionState } from "../components/ConnectionState";
import { useDashboardState } from "@/hooks/os/useDashboardState";

const money = (v) => `$${Number(v || 0).toLocaleString("es-CO")}`;
const n = (v) => Number(v || 0).toLocaleString("es-CO");
const pct = (v) => `${Number(v || 0).toFixed(1)}%`;

export function ExecutiveDashboard() {
  const { cases, subscriptions, partners, partnersKpis, ecosystem, loading, error, lastUpdated, refresh } = useDashboardState();
  const navigate = useNavigate();
  const [countryFilter, setCountryFilter] = useState(null);

  const eco = ecosystem || {};
  const ecoUsers = eco.users || {};
  const ecoRevenue = eco.revenue || {};
  const ecoOrgs = eco.organizations || {};
  const ecoSubs = eco.subscriptions || {};
  const ecoNotif = eco.notifications || {};
  const ecoAi = eco.ai || {};
  const ecoAlerts = useMemo(() => eco.alerts || {}, [eco.alerts]);
  const ecoLeads = eco.leads || {};

  const conversion = ecoLeads.total ? ((ecoLeads.converted / ecoLeads.total) * 100).toFixed(1) : 0;

  const countryData = useMemo(() => {
    if (!ecoUsers.byCountry) return [];
    return Object.entries(ecoUsers.byCountry).map(([label, value]) => ({ label, value })).sort((a, b) => b.value - a.value);
  }, [ecoUsers.byCountry]);

  const alerts = useMemo(() => [
    ecoAlerts.pendingCases > 0 && { tone: "atencion", text: `${ecoAlerts.pendingCases} operación(es) sin asignar.` },
    ecoAlerts.overdueInvoices > 0 && { tone: "riesgo", text: `${ecoAlerts.overdueInvoices} factura(s) vencida(s).` },
    ecoAlerts.unreadNotifications > 5 && { tone: "atencion", text: `${ecoAlerts.unreadNotifications} notificaciones sin leer.` },
  ].filter(Boolean), [ecoAlerts]);

  const empty = !loading && !error && !ecosystem && cases.length === 0;
  if (loading || error || empty) {
    return <ConnectionState loading={loading} error={error} empty={empty} title="Centro de Control LATAM" />;
  }

  const filteredCountryLabel = countryFilter || "Todos los países";

  const ops = [
    { key: "overdue", label: "Facturas vencidas", count: ecoAlerts.overdueInvoices || 0, icon: Receipt, accent: "#ef4444", to: "/admin/billing", tone: "alert" },
    { key: "pending", label: "Operaciones pendientes", count: ecoAlerts.pendingCases || 0, icon: Clock, accent: "#f59e0b", to: "/admin/admission-requests", tone: "alert" },
    { key: "unread", label: "Notificaciones", count: ecoNotif.unread || 0, icon: Bell, accent: "#8b5cf6", to: "/admin/notifications" },
    { key: "partners", label: "Agentes registrados", count: eco.partners?.total || 0, icon: Handshake, accent: "#10b981", to: "/admin/partners" },
    { key: "implementations", label: "Despliegues", count: eco.implementations?.total || 0, icon: Rocket, accent: "#06b6d4", to: "/admin/implementations" },
    { key: "leads", label: "Leads activos", count: ecoLeads.total || 0, icon: TrendingUp, accent: "#f97316", to: "/admin/sales-command-center" },
  ];

  const services = [
    { key: "backend", label: "Backend API", status: "active", icon: Server },
    { key: "mongodb", label: "MongoDB", status: "active", icon: Database },
    { key: "api", label: "REST API", status: "active", icon: Activity },
    { key: "email", label: "Email (Resend)", status: ecoNotif.total > 0 ? "active" : "warning", icon: Mail },
    { key: "realtime", label: "Polling (5s)", status: "active", icon: Wifi },
    { key: "render", label: "Render", status: "active", icon: Server },
  ];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <h1 className="text-lg font-bold text-white">Executive Dashboard · <span className="text-[#06b6d4]">Centro de Control LATAM</span></h1>
          <div className="text-[11px] text-white/40 mt-0.5">
            {filteredCountryLabel} · datos en tiempo real · {lastUpdated ? `actualizado ${new Date(lastUpdated).toLocaleTimeString("es-CO")}` : ""}
          </div>
        </div>
        <div className="flex items-center gap-2">
          {countryFilter && (
            <button onClick={() => setCountryFilter(null)} className="text-xs text-[#06b6d4] hover:underline">
              ✕ Quitar filtro
            </button>
          )}
          <button onClick={refresh} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-white/10 bg-white/5 text-white/60 hover:text-white text-xs">
            <RefreshCw className="w-3.5 h-3.5" /> Refrescar
          </button>
        </div>
      </div>

      {/* ── KPIs EJECUTIVOS — NAVEGABLES ── */}
      <section className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-3">
        <NavCard title="Usuarios" value={n(ecoUsers.total)} subtitle={`${n(ecoUsers.active)} activos`} icon={Users} accent="#3b82f6" to="/admin/users" navigate={navigate} />
        <NavCard title="Profesionales" value={n(ecoUsers.professionals)} subtitle={`${n(ecoUsers.newMonth)} nuevos`} icon={UserPlus} accent="#8b5cf6" to="/admin/users" navigate={navigate} />
        <NavCard title="Organizaciones" value={n(ecoOrgs.total)} subtitle={`${n(ecoOrgs.active)} activas`} icon={Building2} accent="#06b6d4" to="/admin/organizations" navigate={navigate} />
        <NavCard title="Agentes" value={n(eco.partners?.total || 0)} subtitle="red comercial" icon={Handshake} accent="#ec4899" to="/admin/partners" navigate={navigate} />
        <NavCard title="Ventas del día" value={money(ecoRevenue.salesToday)} subtitle={`${ecoRevenue.salesCountToday || 0} transacciones`} icon={DollarSign} accent="#10b981" to="/admin/sales-command-center" navigate={navigate} />
        <NavCard title="Ventas del mes" value={money(ecoRevenue.salesMonth)} subtitle={`${ecoRevenue.salesCountMonth || 0} transacciones`} icon={TrendingUp} accent="#f97316" to="/admin/sales-command-center" navigate={navigate} />
        <NavCard title="MRR" value={money(ecoRevenue.mrr)} subtitle="recurrente mensual" icon={CreditCard} accent="#10b981" to="/admin/billing" navigate={navigate} />
        <NavCard title="ARR" value={money(ecoRevenue.arr)} subtitle="recurrente anual" icon={CreditCard} accent="#14b8a6" to="/admin/billing" navigate={navigate} />
        <NavCard title="Conversión" value={pct(conversion)} subtitle={`${n(ecoLeads.converted)}/${n(ecoLeads.total)} leads`} icon={TrendingUp} accent="#f59e0b" to="/admin/sales-command-center" navigate={navigate} />
        <NavCard title="Ingresos" value={money(ecoRevenue.totalRevenue)} subtitle={`${ecoRevenue.paidInvoices} facturas`} icon={Receipt} accent="#10b981" to="/admin/billing" navigate={navigate} />
        <NavCard title="Facturación pendiente" value={money(ecoRevenue.pendingRevenue)} subtitle={`${ecoRevenue.overdueInvoices} vencidas`} icon={AlertTriangle} accent="#ef4444" to="/admin/billing" navigate={navigate} />
        <NavCard title="Suscripciones" value={n(ecoSubs.active || subscriptions.length)} subtitle={`${n(ecoSubs.trial)} en prueba`} icon={CreditCard} accent="#ec4899" to="/admin/subscription-center" navigate={navigate} />
        <NavCard title="Verticales" value={n(2)} subtitle="Legal · One" icon={Layers} accent="#8b5cf6" to="/admin/verticals" navigate={navigate} />
        <NavCard title="IA" value={n(ecoAi.conversations)} subtitle={`${n(ecoAi.totalTokens)} tokens`} icon={Bot} accent="#a855f7" to="/admin/ai-command-center" navigate={navigate} />
        <NavCard title="Analytics" value="Global" subtitle="inteligencia" icon={BarChart3} accent="#06b6d4" to="/admin/analytics" navigate={navigate} />
      </section>

      {/* ── CENTRO DE OPERACIONES ── */}
      <section>
        <h2 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-3">Centro de Operaciones</h2>
        <OperationsCenter items={ops} />
      </section>

      {/* ── MAPA LATAM (distribución por país) ── */}
      <section>
        <h2 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-3">Mapa LATAM · Distribución por país</h2>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="lg:col-span-2 rounded-2xl border border-white/10 bg-white/[0.03] p-5">
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2">
              {countryData.map((c) => (
                <button
                  key={c.label}
                  onClick={() => setCountryFilter(c.label === countryFilter ? null : c.label)}
                  className={`text-left p-3 rounded-xl border transition-all ${
                    c.label === countryFilter
                      ? "border-[#06b6d4]/60 bg-[#06b6d4]/10"
                      : "border-white/10 bg-white/[0.02] hover:border-white/20"
                  }`}
                >
                  <div className="text-sm font-semibold text-white">{c.label}</div>
                  <div className="text-lg font-bold text-[#06b6d4]">{c.value}</div>
                  <div className="text-[10px] text-white/40">usuarios</div>
                </button>
              ))}
            </div>
          </div>
          <CasesChart data={countryData.slice(0, 8)} title="Usuarios por país" />
        </div>
      </section>

      {/* ── REVENUE & VENTAS + ALERTAS ── */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-4">Ingresos & Ventas</h3>
          <ul className="space-y-3 text-sm">
            <li className="flex justify-between"><span className="text-white/60">Ventas hoy</span><span className="text-white font-semibold">{money(ecoRevenue.salesToday)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Ventas mes</span><span className="text-white font-semibold">{money(ecoRevenue.salesMonth)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">MRR</span><span className="text-[#10b981] font-semibold">{money(ecoRevenue.mrr)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">ARR</span><span className="text-[#10b981] font-semibold">{money(ecoRevenue.arr)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Total facturado</span><span className="text-white font-semibold">{money(ecoRevenue.totalRevenue)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Pendiente cobro</span><span className="text-[#f59e0b] font-semibold">{money(ecoRevenue.pendingRevenue)}</span></li>
          </ul>
        </div>

        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-4">Ecosistema</h3>
          <ul className="space-y-3 text-sm">
            <li className="flex justify-between"><span className="text-white/60">Usuarios totales</span><span className="text-white font-semibold">{n(ecoUsers.total)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Organizaciones</span><span className="text-white font-semibold">{n(ecoOrgs.total)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Suscripciones</span><span className="text-white font-semibold">{n(ecoSubs.total || subscriptions.length)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Notificaciones</span><span className="text-white font-semibold">{n(ecoNotif.total)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Leads totales</span><span className="text-white font-semibold">{n(ecoLeads.total)}</span></li>
            <li className="flex justify-between"><span className="text-white/60">Convertidos</span><span className="text-[#10b981] font-semibold">{n(ecoLeads.converted)}</span></li>
          </ul>
        </div>

        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-4">Alertas del ecosistema</h3>
          {alerts.length ? (
            <ul className="space-y-3">{alerts.map((a, i) => <li key={i} className="flex items-start gap-3"><StatusBadge tone={a.tone} /><span className="text-sm text-white/70">{a.text}</span></li>)}</ul>
          ) : <div className="flex items-center gap-2 text-sm text-white/40"><CheckCircle2 className="w-4 h-4 text-[#10b981]" /> Todo en orden. Sin alertas activas.</div>}
        </div>
      </section>

      {/* ── ESTADO DEL ECOSISTEMA ── */}
      <section>
        <h2 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-3">Estado del ecosistema</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          {services.map((svc) => {
            const SvcIcon = svc.icon;
            const color = svc.status === "active" ? "#10b981" : svc.status === "warning" ? "#f59e0b" : "#ef4444";
            return (
              <div key={svc.key} className="rounded-xl border border-white/10 bg-white/[0.03] p-3 flex items-center gap-3">
                <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ background: `${color}1a` }}>
                  <SvcIcon className="w-4 h-4" style={{ color }} />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="text-[11px] text-white/60 truncate">{svc.label}</div>
                  <div className="text-xs font-semibold" style={{ color }}>
                    {svc.status === "active" ? "Activo" : svc.status === "warning" ? "Advertencia" : "Error"}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* ── ACTIVIDAD EN TIEMPO REAL ── */}
      <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
        <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-4">Actividad en tiempo real</h3>
        <ActivityFeed ecosystem={eco} />
      </section>
    </div>
  );
}

function NavCard({ title, value, subtitle, icon: Icon, accent, to, navigate }) {
  return (
    <button
      onClick={() => navigate(to)}
      className="text-left rounded-2xl border border-white/10 bg-white/[0.03] backdrop-blur-md p-4 transition-all hover:border-white/20 hover:bg-white/[0.05] group"
    >
      <div className="flex items-start justify-between">
        <div className="text-[10px] uppercase tracking-wider text-white/50 font-semibold">{title}</div>
        {Icon && (
          <div className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 transition-transform group-hover:scale-110"
            style={{ background: `${accent}1a`, border: `1px solid ${accent}40` }}>
            <Icon className="w-3.5 h-3.5" style={{ color: accent }} />
          </div>
        )}
      </div>
      <div className="mt-2 text-xl font-bold text-white">{value}</div>
      {subtitle && <div className="text-[11px] text-white/40 mt-0.5">{subtitle}</div>}
    </button>
  );
}

function ActivityFeed({ ecosystem }) {
  const items = useMemo(() => {
    const feed = [];
    const u = ecosystem.users || {};
    const r = ecosystem.revenue || {};
    const l = ecosystem.leads || {};
    const a = ecosystem.ai || {};
    const o = ecosystem.organizations || {};

    if (u.total) feed.push({ icon: Users, color: "#3b82f6", text: `${u.total} usuarios registrados en la plataforma`, detail: `${u.active} activos · ${u.professionals} profesionales` });
    if (o.total) feed.push({ icon: Building2, color: "#06b6d4", text: `${o.total} organizaciones en el ecosistema`, detail: `${o.active} activas` });
    if (r.paidInvoices) feed.push({ icon: DollarSign, color: "#10b981", text: `${r.paidInvoices} pagos procesados`, detail: `${money(r.totalRevenue)} recaudados` });
    if (r.salesCountMonth) feed.push({ icon: TrendingUp, color: "#f97316", text: `${r.salesCountMonth} ventas este mes`, detail: money(r.salesMonth) });
    if (l.total) feed.push({ icon: UserPlus, color: "#8b5cf6", text: `${l.total} leads en el pipeline`, detail: `${l.converted} convertidos` });
    if (a.conversations) feed.push({ icon: Bot, color: "#a855f7", text: `${a.conversations} conversaciones IA procesadas`, detail: `${a.totalTokens} tokens consumidos` });
    if (ecosystem.notifications?.total) feed.push({ icon: Bell, color: "#f59e0b", text: `${ecosystem.notifications.total} notificaciones generadas`, detail: `${ecosystem.notifications.unread} pendientes` });
    if (ecosystem.implementations?.total) feed.push({ icon: Rocket, color: "#06b6d4", text: `${ecosystem.implementations.total} despliegue(s) registrados` });

    return feed;
  }, [ecosystem]);

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
      {items.map((item, i) => {
        const ItemIcon = item.icon;
        return (
          <div key={i} className="flex items-start gap-3 p-3 rounded-xl border border-white/5 bg-white/[0.02]">
            <div className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0" style={{ background: `${item.color}1a` }}>
              <ItemIcon className="w-4 h-4" style={{ color: item.color }} />
            </div>
            <div className="min-w-0 flex-1">
              <div className="text-sm text-white/80">{item.text}</div>
              {item.detail && <div className="text-[11px] text-white/40 mt-0.5">{item.detail}</div>}
            </div>
          </div>
        );
      })}
    </div>
  );
}

export default ExecutiveDashboard;
