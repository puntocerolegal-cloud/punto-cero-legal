import React, { useState, useEffect, useCallback } from "react";
import { ShieldCheck, ShieldX, Eye, Mail, Phone, MapPin, Building2, Calendar, User, FileText, CheckCircle2, XCircle, Clock, Search, Filter } from "lucide-react";
import { MetricCard, StatusBadge, EmptyState } from "@/shared/components";
import { API } from "@/config/api";

const API_BASE = API;

export function AdmissionRequests() {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState("all"); // all | pending | approved | rejected
  const [search, setSearch] = useState("");
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [actionLoading, setActionLoading] = useState({});

  const loadRequests = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      const token = localStorage.getItem("access_token");
      if (!token) {
        throw new Error("No autenticado");
      }

      // Cargar solicitudes de usuarios (lawyers)
      const usersRes = await fetch(`${API_BASE}/admin/access-audit/pending`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      // Cargar solicitudes de firmas
      const firmsRes = await fetch(`${API_BASE}/firms/status/pending`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (!usersRes.ok && !firmsRes.ok) {
        throw new Error("Error al cargar solicitudes");
      }

      const usersData = usersRes.ok ? await usersRes.json() : { users: [] };
      const firmsData = firmsRes.ok ? await firmsRes.json() : { data: [] };

      // Normalizar datos de usuarios
      const userRequests = (usersData.users || []).map((u) => ({
        id: u.id,
        type: "user",
        name: u.full_name,
        email: u.email,
        phone: u.phone || "—",
        country: u.country || "—",
        specialty: u.specialty || "—",
        status: u.status === "PENDING_VERIFICATION" ? "pending" : (u.is_verified ? "approved" : "rejected"),
        createdAt: u.created_at,
        metadata: {
          bar_number: u.bar_number,
          firm_name: u.firm_name,
          id_document: u.id_document,
        },
      }));

      // Normalizar datos de firmas
      const firmRequests = (firmsData.data || []).map((f) => ({
        id: f.id,
        type: "firm",
        name: f.owner_name,
        email: f.owner_email,
        phone: f.phone || "—",
        country: f.country || "—",
        specialty: "Firma",
        status: f.approval_status === "pending" ? "pending" : (f.approval_status === "approved" ? "approved" : "rejected"),
        createdAt: f.created_at,
        metadata: {
          firm_name: f.name,
          nit: f.nit,
          plan: f.plan,
          trial_status: f.trial_status,
        },
      }));

      // Combinar y ordenar por fecha
      const allRequests = [...userRequests, ...firmRequests].sort(
        (a, b) => new Date(b.createdAt) - new Date(a.createdAt)
      );

      setRequests(allRequests);
    } catch (err) {
      setError(err.message);
      console.error("Error loading requests:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadRequests();
  }, [loadRequests]);

  const handleApprove = async (request) => {
    if (!confirm(`¿Aprobar solicitud de ${request.name}?`)) return;

    try {
      setActionLoading((prev) => ({ ...prev, [request.id]: true }));

      const token = localStorage.getItem("access_token");
      const endpoint = request.type === "user" 
        ? `${API_BASE}/admin/access-audit/${request.id}/approve`
        : `${API_BASE}/firms/${request.id}/approve`;

      const res = await fetch(endpoint, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
      });

      if (!res.ok) {
        const error = await res.json();
        throw new Error(error.detail || "Error al aprobar");
      }

      const result = await res.json();
      alert(`✅ Solicitud aprobada exitosamente.\n\n${result.message || ""}\n\nCredenciales enviadas por email.`);
      
      // Recargar lista
      await loadRequests();
      setSelectedRequest(null);
    } catch (err) {
      alert(`❌ Error: ${err.message}`);
      console.error("Error approving:", err);
    } finally {
      setActionLoading((prev) => ({ ...prev, [request.id]: false }));
    }
  };

  const handleReject = async (request) => {
    const reason = prompt("Motivo del rechazo (se enviará por email):");
    if (!reason) return;

    try {
      setActionLoading((prev) => ({ ...prev, [request.id]: true }));

      const token = localStorage.getItem("access_token");
      const endpoint = request.type === "user"
        ? `${API_BASE}/admin/access-audit/${request.id}/reject`
        : `${API_BASE}/firms/${request.id}/reject`;

      const body = request.type === "firm" ? { reason } : {};

      const res = await fetch(endpoint, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
      });

      if (!res.ok) {
        const error = await res.json();
        throw new Error(error.detail || "Error al rechazar");
      }

      const result = await res.json();
      alert(`✅ Solicitud rechazada.\n\n${result.message || ""}\n\nNotificación enviada por email.`);
      
      // Recargar lista
      await loadRequests();
      setSelectedRequest(null);
    } catch (err) {
      alert(`❌ Error: ${err.message}`);
      console.error("Error rejecting:", err);
    } finally {
      setActionLoading((prev) => ({ ...prev, [request.id]: false }));
    }
  };

  // Filtrar solicitudes
  const filteredRequests = requests.filter((req) => {
    if (filter !== "all" && req.status !== filter) return false;
    if (search) {
      const searchLower = search.toLowerCase();
      return (
        req.name.toLowerCase().includes(searchLower) ||
        req.email.toLowerCase().includes(searchLower) ||
        (req.country && req.country.toLowerCase().includes(searchLower))
      );
    }
    return true;
  });

  // Estadísticas
  const stats = {
    total: requests.length,
    pending: requests.filter((r) => r.status === "pending").length,
    approved: requests.filter((r) => r.status === "approved").length,
    rejected: requests.filter((r) => r.status === "rejected").length,
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-white/60">Cargando solicitudes...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-2xl border border-red-500/30 bg-red-500/10 p-6">
        <div className="flex items-center gap-3 text-red-400">
          <XCircle className="w-6 h-6" />
          <div>
            <h3 className="font-semibold">Error al cargar solicitudes</h3>
            <p className="text-sm text-red-400/80 mt-1">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white mb-2">Solicitudes de Incorporación</h1>
        <p className="text-white/60 text-sm">
          Gestiona las solicitudes de registro de abogados y firmas jurídicas
        </p>
      </div>

      {/* Estadísticas */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard title="Total Solicitudes" value={stats.total} icon={FileText} accent="#3b82f6" />
        <MetricCard title="Pendientes" value={stats.pending} icon={Clock} accent="#f59e0b" subtitle="Requieren revisión" />
        <MetricCard title="Aprobadas" value={stats.approved} icon={CheckCircle2} accent="#10b981" />
        <MetricCard title="Rechazadas" value={stats.rejected} icon={XCircle} accent="#ef4444" />
      </section>

      {/* Filtros y búsqueda */}
      <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-4">
        <div className="flex flex-col sm:flex-row gap-3">
          {/* Búsqueda */}
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/40" />
            <input
              type="text"
              placeholder="Buscar por nombre, email o país..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white placeholder-white/40 text-sm focus:outline-none focus:border-[#f97316]/50"
            />
          </div>

          {/* Filtro por estado */}
          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-white/40" />
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-[#f97316]/50"
            >
              <option value="all">Todos</option>
              <option value="pending">Pendientes</option>
              <option value="approved">Aprobados</option>
              <option value="rejected">Rechazados</option>
            </select>
          </div>
        </div>
      </section>

      {/* Lista de solicitudes */}
      <section className="rounded-2xl border border-white/10 bg-white/[0.03] overflow-hidden">
        {filteredRequests.length === 0 ? (
          <EmptyState
            icon={FileText}
            title="No hay solicitudes"
            description={
              search || filter !== "all"
                ? "No se encontraron solicitudes con los filtros aplicados"
                : "Las nuevas solicitudes aparecerán aquí"
            }
            className="py-12"
          />
        ) : (
          <div className="divide-y divide-white/5">
            {filteredRequests.map((request) => (
              <div
                key={`${request.type}-${request.id}`}
                className="p-4 hover:bg-white/[0.02] transition-colors"
              >
                <div className="flex items-start justify-between gap-4">
                  {/* Información principal */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-2">
                      <h3 className="font-semibold text-white truncate">{request.name}</h3>
                      <StatusBadge
                        tone={
                          request.status === "pending"
                            ? "atencion"
                            : request.status === "approved"
                            ? "active"
                            : "error"
                        }
                        label={
                          request.status === "pending"
                            ? "Pendiente"
                            : request.status === "approved"
                            ? "Aprobado"
                            : "Rechazado"
                        }
                      />
                      <span className="text-xs text-white/40 px-2 py-0.5 rounded bg-white/5">
                        {request.type === "firm" ? "Firma" : "Abogado"}
                      </span>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm text-white/60">
                      <div className="flex items-center gap-2">
                        <Mail className="w-3.5 h-3.5 text-white/40" />
                        <span className="truncate">{request.email}</span>
                      </div>
                      {request.phone && request.phone !== "—" && (
                        <div className="flex items-center gap-2">
                          <Phone className="w-3.5 h-3.5 text-white/40" />
                          <span>{request.phone}</span>
                        </div>
                      )}
                      {request.country && request.country !== "—" && (
                        <div className="flex items-center gap-2">
                          <MapPin className="w-3.5 h-3.5 text-white/40" />
                          <span>{request.country}</span>
                        </div>
                      )}
                      {request.specialty && request.specialty !== "—" && (
                        <div className="flex items-center gap-2">
                          <Building2 className="w-3.5 h-3.5 text-white/40" />
                          <span className="truncate">{request.specialty}</span>
                        </div>
                      )}
                      <div className="flex items-center gap-2">
                        <Calendar className="w-3.5 h-3.5 text-white/40" />
                        <span>{new Date(request.createdAt).toLocaleDateString("es-CO")}</span>
                      </div>
                    </div>

                    {/* Acciones */}
                    {request.status === "pending" && (
                      <div className="flex gap-2 mt-3">
                        <button
                          onClick={() => handleApprove(request)}
                          disabled={actionLoading[request.id]}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-green-500/10 border border-green-500/30 text-green-400 text-sm hover:bg-green-500/20 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          <CheckCircle2 className="w-4 h-4" />
                          {actionLoading[request.id] ? "Procesando..." : "Aprobar"}
                        </button>
                        <button
                          onClick={() => handleReject(request)}
                          disabled={actionLoading[request.id]}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-sm hover:bg-red-500/20 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          <XCircle className="w-4 h-4" />
                          {actionLoading[request.id] ? "Procesando..." : "Rechazar"}
                        </button>
                        <button
                          onClick={() => setSelectedRequest(request)}
                          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/5 border border-white/10 text-white/70 text-sm hover:bg-white/10"
                        >
                          <Eye className="w-4 h-4" />
                          Ver Detalle
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Modal de detalle */}
      {selectedRequest && (
        <div
          className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4"
          onClick={() => setSelectedRequest(null)}
        >
          <div
            className="bg-[#0f172a] border border-white/10 rounded-2xl p-6 max-w-2xl w-full max-h-[90vh] overflow-y-auto"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-bold text-white">Detalle de Solicitud</h2>
              <button
                onClick={() => setSelectedRequest(null)}
                className="text-white/40 hover:text-white"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4">
              {/* Tipo y estado */}
              <div className="flex items-center gap-2">
                <span className="text-xs px-2 py-1 rounded bg-white/5 text-white/60">
                  {selectedRequest.type === "firm" ? "Firma Jurídica" : "Abogado"}
                </span>
                <StatusBadge
                  tone={
                    selectedRequest.status === "pending"
                      ? "atencion"
                      : selectedRequest.status === "approved"
                      ? "active"
                      : "error"
                  }
                  label={
                    selectedRequest.status === "pending"
                      ? "Pendiente"
                      : selectedRequest.status === "approved"
                      ? "Aprobado"
                      : "Rechazado"
                  }
                />
              </div>

              {/* Información básica */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="text-xs text-white/40 block mb-1">Nombre</label>
                  <div className="text-white font-medium">{selectedRequest.name}</div>
                </div>
                <div>
                  <label className="text-xs text-white/40 block mb-1">Email</label>
                  <div className="text-white">{selectedRequest.email}</div>
                </div>
                {selectedRequest.phone && selectedRequest.phone !== "—" && (
                  <div>
                    <label className="text-xs text-white/40 block mb-1">Teléfono</label>
                    <div className="text-white">{selectedRequest.phone}</div>
                  </div>
                )}
                {selectedRequest.country && selectedRequest.country !== "—" && (
                  <div>
                    <label className="text-xs text-white/40 block mb-1">País</label>
                    <div className="text-white">{selectedRequest.country}</div>
                  </div>
                )}
                {selectedRequest.specialty && selectedRequest.specialty !== "—" && (
                  <div>
                    <label className="text-xs text-white/40 block mb-1">Especialidad</label>
                    <div className="text-white">{selectedRequest.specialty}</div>
                  </div>
                )}
                <div>
                  <label className="text-xs text-white/40 block mb-1">Fecha de registro</label>
                  <div className="text-white">
                    {new Date(selectedRequest.createdAt).toLocaleString("es-CO")}
                  </div>
                </div>
              </div>

              {/* Metadata específica */}
              {selectedRequest.metadata && (
                <div className="border-t border-white/10 pt-4">
                  <h3 className="text-sm font-semibold text-white/70 mb-3">Información Adicional</h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {selectedRequest.metadata.firm_name && (
                      <div>
                        <label className="text-xs text-white/40 block mb-1">Firma</label>
                        <div className="text-white text-sm">{selectedRequest.metadata.firm_name}</div>
                      </div>
                    )}
                    {selectedRequest.metadata.nit && (
                      <div>
                        <label className="text-xs text-white/40 block mb-1">NIT</label>
                        <div className="text-white text-sm">{selectedRequest.metadata.nit}</div>
                      </div>
                    )}
                    {selectedRequest.metadata.bar_number && (
                      <div>
                        <label className="text-xs text-white/40 block mb-1">Tarjeta Profesional</label>
                        <div className="text-white text-sm">{selectedRequest.metadata.bar_number}</div>
                      </div>
                    )}
                    {selectedRequest.metadata.plan && (
                      <div>
                        <label className="text-xs text-white/40 block mb-1">Plan de Interés</label>
                        <div className="text-white text-sm">{selectedRequest.metadata.plan}</div>
                      </div>
                    )}
                    {selectedRequest.metadata.trial_status && (
                      <div>
                        <label className="text-xs text-white/40 block mb-1">Estado de Trial</label>
                        <div className="text-white text-sm">{selectedRequest.metadata.trial_status}</div>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Acciones */}
              {selectedRequest.status === "pending" && (
                <div className="flex gap-2 pt-4 border-t border-white/10">
                  <button
                    onClick={() => handleApprove(selectedRequest)}
                    disabled={actionLoading[selectedRequest.id]}
                    className="flex-1 inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-green-500/10 border border-green-500/30 text-green-400 hover:bg-green-500/20 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <CheckCircle2 className="w-5 h-5" />
                    {actionLoading[selectedRequest.id] ? "Procesando..." : "Aprobar y Enviar Credenciales"}
                  </button>
                  <button
                    onClick={() => handleReject(selectedRequest)}
                    disabled={actionLoading[selectedRequest.id]}
                    className="flex-1 inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 hover:bg-red-500/20 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <XCircle className="w-5 h-5" />
                    {actionLoading[selectedRequest.id] ? "Procesando..." : "Rechazar"}
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AdmissionRequests;