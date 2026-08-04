import React, { useEffect, useState } from "react";
import {
  ShieldCheck, ShieldAlert, Users, Lock, AlertTriangle,
  Activity, Eye, UserX, LogIn, Key,
} from "lucide-react";
import { MetricCard } from "@/shared/components";
import axios from "axios";
import { API } from "@/config/api";

export function SecurityDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const token = localStorage.getItem("pcl_token") || localStorage.getItem("access_token");
        const res = await axios.get(`${API}/security/dashboard`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        setData(res.data);
      } catch (e) {
        setData(null);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin w-12 h-12 border-4 border-[#3b82f6]/20 border-t-[#3b82f6] rounded-full" />
      </div>
    );
  }

  const kpis = data?.KPIS || {};
  const alerts = data?.ALERTS || [];
  const events = data?.EVENTS || [];
  const access = data?.ACCESS_SUMMARY || {};
  const statusDist = data?.STATUS_DISTRIBUTION || [];

  const metrics = [
    { title: "Usuarios totales", value: kpis.totalUsers || 0, icon: Users, accent: "#3b82f6" },
    { title: "Sesiones hoy", value: kpis.sessionsToday || 0, icon: LogIn, accent: "#10b981" },
    { title: "Usuarios bloqueados", value: kpis.blockedUsers || 0, icon: UserX, accent: "#ef4444" },
    { title: "Intentos fallidos (7d)", value: kpis.failedLogins7d || 0, icon: Lock, accent: "#f59e0b" },
    { title: "Logins sospechosos", value: kpis.suspiciousLogins7d || 0, icon: ShieldAlert, accent: "#ec4899" },
    { title: "Permisos críticos", value: kpis.criticalPermissions || 0, icon: Key, accent: "#8b5cf6" },
  ];

  return (
    <div className="space-y-8">
      <div className="rounded-xl border border-[#3b82f6]/30 bg-[#3b82f6]/[0.06] px-4 py-2.5 text-xs text-[#93c5fd]">
        Centro de Seguridad · identidad, accesos, auditoría y alertas del ecosistema.
      </div>

      {/* KPIs */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {metrics.map((m) => <MetricCard key={m.title} {...m} />)}
      </section>

      {/* Alerts */}
      {alerts.length > 0 && (
        <section className="space-y-3">
          <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold">Alertas de Seguridad</h3>
          {alerts.map((alert, i) => (
            <div
              key={i}
              className={`flex items-start gap-3 p-4 rounded-lg border ${
                alert.severity === "alert"
                  ? "bg-red-500/10 border-red-500/30"
                  : alert.severity === "warning"
                  ? "bg-yellow-500/10 border-yellow-500/30"
                  : "bg-blue-500/10 border-blue-500/30"
              }`}
            >
              <AlertTriangle
                className={`w-5 h-5 flex-shrink-0 mt-0.5 ${
                  alert.severity === "alert" ? "text-red-400" : alert.severity === "warning" ? "text-yellow-400" : "text-blue-400"
                }`}
              />
              <div className="flex-1">
                <p className="text-white font-medium text-sm">{alert.message}</p>
              </div>
              {alert.count > 0 && (
                <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-white/10">{alert.count}</span>
              )}
            </div>
          ))}
        </section>
      )}

      {/* Access Distribution */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="rounded-2xl border border-white/10 bg-white/[0.03] backdrop-blur-md p-5">
          <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-4">Distribución de Accesos</h3>
          <div className="space-y-3">
            {[
              { label: "Administradores", value: access.admins, color: "#ef4444" },
              { label: "Dueños de firma", value: access.firmOwners, color: "#f97316" },
              { label: "Abogados", value: access.lawyers, color: "#3b82f6" },
              { label: "Clientes", value: access.clients, color: "#10b981" },
              { label: "Agentes comerciales", value: access.agents, color: "#ec4899" },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ background: row.color }} />
                  <span className="text-sm text-white/70">{row.label}</span>
                </div>
                <span className="text-sm font-bold text-white">{row.value || 0}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-white/10 bg-white/[0.03] backdrop-blur-md p-5">
          <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-4">Estado de Usuarios</h3>
          <div className="space-y-3">
            {statusDist.map((s) => {
              const pct = kpis.totalUsers ? Math.round((s.value / kpis.totalUsers) * 100) : 0;
              return (
                <div key={s.label}>
                  <div className="flex justify-between mb-1">
                    <span className="text-sm text-white/70">{s.label}</span>
                    <span className="text-xs text-white/50">{s.value} ({pct}%)</span>
                  </div>
                  <div className="h-2 rounded-full bg-white/5 overflow-hidden">
                    <div className="h-full rounded-full transition-all" style={{ width: `${pct}%`, background: s.color }} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Recent Events */}
      <section className="rounded-2xl border border-white/10 bg-white/[0.03] backdrop-blur-md p-5">
        <h3 className="text-sm uppercase tracking-wider text-white/50 font-semibold mb-4">Últimos Eventos de Auditoría</h3>
        {events.length > 0 ? (
          <div className="space-y-2 max-h-80 overflow-y-auto">
            {events.map((e) => (
              <div key={e.id} className="flex items-center gap-3 px-3 py-2 rounded-lg bg-white/[0.02] border border-white/5">
                <Activity className="w-4 h-4 text-white/30 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <span className="text-xs font-medium text-white/80">{e.action}</span>
                  {e.detail && <span className="text-xs text-white/40 ml-2">— {e.detail}</span>}
                </div>
                <span className="text-[10px] text-white/30 flex-shrink-0">{e.user}</span>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8">
            <Eye className="w-8 h-8 text-white/20 mx-auto mb-2" />
            <p className="text-sm text-white/40">Los eventos de seguridad aparecerán aquí conforme se generen.</p>
          </div>
        )}
      </section>
    </div>
  );
}

export default SecurityDashboard;
