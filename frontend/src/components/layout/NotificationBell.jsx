import React, { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import { Bell, X, ChevronRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { API } from '@/config/api';
import { useAuth } from '../../contexts/AuthContext';

const CATEGORY_MAP = {
  case_assigned: 'operaciones',
  case_assigned_manual: 'operaciones',
  case_accepted: 'operaciones',
  new_case: 'operaciones',
  admission_request: 'operaciones',
  new_lawyer: 'operaciones',
  new_firm: 'operaciones',
  new_incorporation: 'operaciones',
  implementation_started: 'operaciones',
  payment_received: 'facturacion',
  payment_rejected: 'facturacion',
  invoice_created: 'facturacion',
  invoice_overdue: 'facturacion',
  subscription_activated: 'facturacion',
  subscription_cancelled: 'facturacion',
  renewal: 'facturacion',
  sale_completed: 'ventas',
  commission_generated: 'ventas',
  proposal_sent: 'ventas',
  referral_converted: 'ventas',
  lead_created: 'ventas',
  lead_converted: 'ventas',
  new_user: 'usuarios',
  user_registered: 'usuarios',
  user_activated: 'usuarios',
  account_status: 'usuarios',
  partner_created: 'agentes',
  partner_converted: 'agentes',
  agent_registered: 'agentes',
  commission_paid: 'agentes',
  login_suspicious: 'seguridad',
  api_key_created: 'seguridad',
  session_new: 'seguridad',
  security_alert: 'seguridad',
  permission_changed: 'seguridad',
  ai_usage: 'ia',
  ai_conversation: 'ia',
  automation_triggered: 'ia',
  vertical_activated: 'sistema',
  system_health: 'sistema',
  deploy_completed: 'sistema',
  agenda_event: 'operaciones',
  growth_alert: 'analytics',
  metric_threshold: 'analytics',
};

const CATEGORY_CONFIG = {
  operaciones: { label: 'Operaciones', color: '#06b6d4', to: '/admin/admission-requests' },
  ventas:      { label: 'Ventas',      color: '#f59e0b', to: '/admin/sales-command-center' },
  facturacion: { label: 'Facturación', color: '#10b981', to: '/admin/billing' },
  usuarios:    { label: 'Usuarios',    color: '#8b5cf6', to: '/admin/users' },
  agentes:     { label: 'Agentes',     color: '#ec4899', to: '/admin/partners' },
  seguridad:   { label: 'Seguridad',   color: '#ef4444', to: '/admin/security' },
  ia:          { label: 'IA',          color: '#a855f7', to: '/admin/ai-command-center' },
  analytics:   { label: 'Analytics',   color: '#3b82f6', to: '/admin/analytics' },
  sistema:     { label: 'Sistema',     color: '#64748b', to: '/admin/observability' },
};

function categorize(type) {
  return CATEGORY_MAP[type] || 'operaciones';
}

export function NotificationBell({ variant = 'lawyer' }) {
  const { user } = useAuth();
  const isAdmin = variant === 'admin';
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [unread, setUnread] = useState(0);
  const [open, setOpen] = useState(false);
  const [selected, setSelected] = useState(null);
  const ref = useRef(null);

  const load = useCallback(async () => {
    try {
      if (isAdmin) {
        const { data } = await axios.get(`${API}/admin-ops/notifications`);
        const list = (Array.isArray(data) ? data : []).map((n) => ({ ...n, _id: n.id || n._id }));
        setItems(list);
        setUnread(list.filter((n) => !n.read).length);
      } else {
        if (!user?.id) return;
        const { data } = await axios.get(`${API}/dashboard/notifications/${user.id}`);
        setItems(data.notifications || []);
        setUnread(data.unread || 0);
      }
    } catch (e) { /* sin datos */ }
  }, [isAdmin, user?.id]);

  useEffect(() => {
    load();
    const t = setInterval(load, 60000);
    return () => clearInterval(t);
  }, [load]);

  useEffect(() => {
    const h = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    document.addEventListener('mousedown', h);
    return () => document.removeEventListener('mousedown', h);
  }, []);

  const grouped = useMemo(() => {
    if (!isAdmin) return null;
    const unreadItems = items.filter((n) => !n.read);
    const groups = {};
    for (const n of unreadItems) {
      const cat = categorize(n.type || n.action_type);
      if (!groups[cat]) groups[cat] = [];
      groups[cat].push(n);
    }
    return groups;
  }, [items, isAdmin]);

  const openDetail = async (n) => {
    if (!n.read) {
      const url = isAdmin
        ? `${API}/admin-ops/notifications/${n._id}/read`
        : `${API}/dashboard/notifications/${n._id}/read`;
      try { await axios.post(url); } catch (e) { /* */ }
    }
    setSelected(n);
    setOpen(false);
    load();

    if (n.action_type === 'admission_request' || n.action_type === 'new_lawyer' || n.action_type === 'new_firm' || n.action_type === 'new_incorporation') {
      const actionUrl = n.action_url || '/admin/admission-requests';
      setTimeout(() => { navigate(actionUrl); }, 300);
    }
  };

  const markAll = async () => {
    try {
      if (isAdmin) {
        await Promise.all(items.filter((n) => !n.read).map((n) => axios.post(`${API}/admin-ops/notifications/${n._id}/read`)));
      } else {
        await axios.post(`${API}/dashboard/notifications/${user.id}/read-all`);
      }
    } catch (e) { /* */ }
    load();
  };

  const goToCategory = (catKey) => {
    const cfg = CATEGORY_CONFIG[catKey];
    if (cfg) {
      setOpen(false);
      navigate(cfg.to);
    }
  };

  return (
    <div className="relative" ref={ref}>
      <button onClick={() => setOpen((o) => !o)} aria-label="Notificaciones" data-testid="notif-bell"
        className="relative w-9 h-9 rounded-xl bg-white/[0.04] border border-white/10 flex items-center justify-center hover:bg-white/10 transition-colors">
        <Bell className="w-4 h-4 text-white/70" />
        {unread > 0 && (
          <span className="absolute -top-1 -right-1 min-w-[16px] h-4 px-1 rounded-full bg-[#ef4444] text-[10px] font-bold flex items-center justify-center" data-testid="notif-count">
            {unread > 9 ? '9+' : unread}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 mt-2 w-80 max-h-[70vh] overflow-y-auto bg-[#0f172a] border border-white/15 rounded-2xl shadow-2xl z-[70]" data-testid="notif-panel">
          <div className="flex items-center justify-between px-4 py-3 border-b border-white/10 sticky top-0 bg-[#0f172a]">
            <span className="font-bold text-sm">{isAdmin ? 'Centro de Actividad' : 'Notificaciones'}</span>
            {unread > 0 && <button onClick={markAll} className="text-[11px] text-[#f97316] hover:underline">Marcar todo leído</button>}
          </div>

          {isAdmin && grouped ? (
            <>
              {Object.keys(CATEGORY_CONFIG).map((catKey) => {
                const catItems = grouped[catKey];
                if (!catItems || catItems.length === 0) return null;
                const cfg = CATEGORY_CONFIG[catKey];
                return (
                  <button key={catKey} onClick={() => goToCategory(catKey)}
                    className="w-full text-left px-4 py-3 border-b border-white/5 hover:bg-white/5 transition-colors flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <span className="w-2 h-2 rounded-full" style={{ background: cfg.color }} />
                      <span className="text-sm font-medium">{cfg.label}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold px-2 py-0.5 rounded-full" style={{ background: `${cfg.color}20`, color: cfg.color }}>
                        {catItems.length}
                      </span>
                      <ChevronRight className="w-3.5 h-3.5 text-white/40" />
                    </div>
                  </button>
                );
              })}
              {unread === 0 && (
                <div className="p-6 text-center text-white/40 text-sm">Sin actividad pendiente</div>
              )}
              {items.length > 0 && (
                <div className="border-t border-white/10 px-4 py-2">
                  <span className="text-[10px] uppercase text-white/30 tracking-wider">Recientes</span>
                </div>
              )}
              {items.slice(0, 5).map((n) => (
                <button key={n._id} onClick={() => openDetail(n)}
                  className={`w-full text-left px-4 py-2.5 border-b border-white/5 hover:bg-white/5 transition-colors ${!n.read ? 'bg-white/[0.03]' : ''}`}>
                  <div className="flex items-start gap-2">
                    {!n.read && <span className="w-2 h-2 rounded-full bg-[#f97316] mt-1.5 flex-shrink-0" />}
                    <div className="flex-1 min-w-0">
                      <div className="text-xs font-semibold truncate">{n.title}</div>
                      <div className="text-[11px] text-white/50 truncate">{n.message}</div>
                    </div>
                  </div>
                </button>
              ))}
            </>
          ) : (
            <>
              {items.length === 0 ? (
                <div className="p-6 text-center text-white/40 text-sm">Sin notificaciones</div>
              ) : items.map((n) => (
                <button key={n._id} onClick={() => openDetail(n)}
                  className={`w-full text-left px-4 py-3 border-b border-white/5 hover:bg-white/5 transition-colors ${!n.read ? 'bg-white/[0.03]' : ''}`}>
                  <div className="flex items-start gap-2">
                    {!n.read && <span className="w-2 h-2 rounded-full bg-[#f97316] mt-1.5 flex-shrink-0" />}
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-semibold truncate">{n.title}</div>
                      <div className="text-xs text-white/50 truncate">{n.message}</div>
                    </div>
                  </div>
                </button>
              ))}
            </>
          )}
        </div>
      )}

      {selected && (
        <div className="fixed inset-0 z-[80] bg-black/70 backdrop-blur-sm flex items-center justify-center p-4" onClick={() => setSelected(null)} data-testid="notif-modal">
          <div className="bg-[#0f172a] border border-white/20 rounded-3xl p-6 max-w-md w-full" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-bold text-lg pr-4">{selected.title}</h3>
              <button onClick={() => setSelected(null)}><X className="w-5 h-5" /></button>
            </div>
            <p className="text-sm text-white/70 whitespace-pre-line">{selected.message}</p>
            {selected.created_at && (
              <div className="text-xs text-white/40 mt-4">{new Date(selected.created_at).toLocaleString('es-CO')}</div>
            )}
            {(selected.action_type === 'admission_request' || selected.action_type === 'new_lawyer' || selected.action_type === 'new_firm' || selected.action_type === 'new_incorporation') && (
              <div className="mt-4 flex gap-2">
                <button
                  onClick={() => {
                    const actionUrl = selected.action_url || '/admin/admission-requests';
                    navigate(actionUrl);
                  }}
                  className="px-4 py-2 bg-[#f97316] hover:bg-[#ea580c] text-white text-sm rounded-lg transition-colors"
                >
                  Ver solicitud
                </button>
                <button
                  onClick={() => setSelected(null)}
                  className="px-4 py-2 bg-white/10 hover:bg-white/20 text-white text-sm rounded-lg transition-colors"
                >
                  Cerrar
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default NotificationBell;
