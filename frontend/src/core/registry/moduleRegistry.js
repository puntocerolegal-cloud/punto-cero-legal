// Registro central de módulos — Punto Cero System Core.
// Única fuente de verdad para la navegación del System OS y el mapa de features
// de las verticales. Centraliza: ruta, icono, flag de datos (mock↔backend) y
// requisito de plan/feature (entitlement). El Sidebar y los gates lo consumen.
//
// Decisión de arquitectura: los módulos administrativos del OS están protegidos
// por ROL (ProtectedRoute), no por plan → `requiredFeature: null` (siempre
// visibles para un admin). El requisito de plan aplica a las features de las
// VERTICALES (LEGAL_MODULES), consumidas por FeatureGate/useEntitlement. Así el
// Sidebar filtra por entitlement sin ocultar secciones admin (retrocompatible).
import {
  LayoutDashboard, Building2, Handshake, CreditCard, Receipt, BarChart3,
  Boxes, Rocket, ShieldCheck, Layers, UsersRound, KeyRound, Tag, BadgeCheck,
  Gift, Bell, Bot, Sparkles, Lock, Megaphone, FolderKanban, Globe, TrendingUp, Brain, Briefcase, Zap, Cpu, Activity,
} from "lucide-react";

// ── Grupos del Sidebar (Administrador Global — Centro de Operaciones) ──
//   operacion=Cian · negocio=Oro · ecosistema=Violeta · inteligencia=Esmeralda · sistema=Gris
export const MODULE_GROUPS = [
  { key: "operacion",     label: "Operación",      accent: "#06b6d4" },
  { key: "negocio",       label: "Negocio",        accent: "#f59e0b" },
  { key: "ecosistema",    label: "Ecosistema",     accent: "#8b5cf6" },
  { key: "inteligencia",  label: "Inteligencia",   accent: "#10b981" },
  { key: "sistema",       label: "Sistema",        accent: "#64748b" },
];

// ── Módulos del System OS (orden = orden en el Sidebar, agrupado por `group`) ──
// requiredFeature: feature de plan exigida (null = solo rol). group: ver MODULE_GROUPS.
// visibleToRoles: array de roles que pueden ver el módulo.
export const MODULE_REGISTRY = [
  // ═══ OPERACIÓN (Cian) ═══
  { key: "executive",          label: "Executive Dashboard",       to: "/admin",                       icon: LayoutDashboard, end: true, area: "os", group: "operacion", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "sales-command",      label: "Sales Center",              to: "/admin/sales-command-center",  icon: TrendingUp,      area: "os", group: "operacion", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "sales-room",         label: "Red Profesional",           to: "/admin/sales-room",            icon: Megaphone,       area: "os", group: "operacion", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general", "socio_comercial"] },
  { key: "admission-requests", label: "Solicitudes",               to: "/admin/admission-requests",    icon: BadgeCheck,      area: "os", group: "operacion", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "master",             label: "Control Maestro",           to: "/admin/master",                icon: ShieldCheck,     area: "os", group: "operacion", requiredFeature: null, flag: null, visibleToRoles: ["admin"] },
  { key: "countries",          label: "Segmentación LATAM",        to: "/admin/countries",             icon: Globe,           area: "os", group: "operacion", requiredFeature: null, flag: null, visibleToRoles: ["admin"] },

  // ═══ NEGOCIO (Oro) ═══
  { key: "subscription-center", label: "Suscripciones & Planes",  to: "/admin/subscription-center",   icon: CreditCard,      area: "os", group: "negocio", requiredFeature: null, flag: "ENABLE_SUBSCRIPTION_CENTER_API", visibleToRoles: ["admin", "admin_general", "socio_comercial", "lawyer"] },
  { key: "billing",             label: "Facturación",             to: "/admin/billing",               icon: Receipt,         area: "os", group: "negocio", requiredFeature: null, flag: "ENABLE_BILLING_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "referrals",           label: "Referidos & Comisiones",  to: "/admin/referrals",             icon: Gift,            area: "os", group: "negocio", requiredFeature: null, flag: "ENABLE_REFERRALS_API", visibleToRoles: ["admin", "admin_general", "socio_comercial", "lawyer"] },
  { key: "commercial-ai",       label: "IA Comercial",            to: "/admin/commercial-ai",         icon: Bot,             area: "os", group: "negocio", requiredFeature: null, flag: "ENABLE_COMMERCIAL_AI_API", visibleToRoles: ["admin", "admin_general", "socio_comercial"] },

  // ═══ ECOSISTEMA (Violeta) ═══
  { key: "partners",       label: "Red de Agentes",    to: "/admin/partners",         icon: Handshake,   area: "os", group: "ecosistema", requiredFeature: null, flag: "ENABLE_PARTNERS_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "users",          label: "Usuarios",         to: "/admin/users",            icon: UsersRound,  area: "os", group: "ecosistema", requiredFeature: null, flag: "ENABLE_USERS_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "organizations",  label: "Organizaciones",   to: "/admin/organizations",    icon: Building2,   area: "os", group: "ecosistema", requiredFeature: null, flag: "ENABLE_ORGANIZATIONS_API", visibleToRoles: ["admin"] },
  { key: "verticals",      label: "Verticales",       to: "/admin/verticals",        icon: Layers,      area: "os", group: "ecosistema", requiredFeature: null, flag: "ENABLE_VERTICALS_API", visibleToRoles: ["admin"] },
  { key: "implementations", label: "Despliegues",     to: "/admin/implementations",  icon: Rocket,      area: "os", group: "ecosistema", requiredFeature: null, flag: "ENABLE_IMPLEMENTATIONS_API", visibleToRoles: ["admin"] },

  // ═══ INTELIGENCIA (Esmeralda) ═══
  { key: "analytics",      label: "Analytics",            to: "/admin/analytics",           icon: BarChart3,   area: "os", group: "inteligencia", requiredFeature: null, flag: "ENABLE_ANALYTICS_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "financial-os",   label: "Financial OS",         to: "/admin/financial-os",        icon: CreditCard,  area: "os", group: "inteligencia", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "ai-copilot",     label: "IA & Automatización",  to: "/admin/ai-command-center",   icon: Brain,       area: "os", group: "inteligencia", requiredFeature: null, flag: null, visibleToRoles: ["admin"] },

  // ═══ SISTEMA (Gris) ═══
  { key: "roles",          label: "Roles",                to: "/admin/roles",            icon: ShieldCheck, area: "os", group: "sistema", requiredFeature: null, flag: "ENABLE_ROLES_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "permissions",    label: "Permisos",             to: "/admin/permissions",      icon: KeyRound,    area: "os", group: "sistema", requiredFeature: null, flag: "ENABLE_PERMISSIONS_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "security",       label: "Seguridad",            to: "/admin/security",         icon: ShieldCheck, area: "os", group: "sistema", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "inventory",      label: "Inventario SaaS",      to: "/admin/inventory",        icon: Boxes,       area: "os", group: "sistema", requiredFeature: null, flag: "ENABLE_INVENTORY_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "observability",  label: "Observability",        to: "/admin/observability",    icon: Activity,    area: "os", group: "sistema", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "support-access", label: "Accesos de Soporte",   to: "/admin/support-access",   icon: Lock,        area: "os", group: "sistema", requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },

  // ── Módulos ocultos del menú admin (rutas funcionales, accesibles directamente) ──
  // Pertenecen a dashboards de verticales. No aparecen en el sidebar del Admin Global.
  { key: "legal-os",       label: "Legal Operating System", to: "/admin/legal-os",          icon: Cpu,         area: "vertical", group: null, requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "firm",           label: "Dashboard de Firma",     to: "/admin/firm-dashboard",    icon: Building2,   area: "vertical", group: null, requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "cases-portal",   label: "Portal de Casos",        to: "/admin/cases-portal",      icon: FolderKanban, area: "vertical", group: null, requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general", "lawyer"] },
  { key: "firms",          label: "Directorio de Firmas",   to: "/admin/firms",             icon: Building2,   area: "vertical", group: null, requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  // Rutas legacy unificadas (mantienen accesibilidad directa)
  { key: "ai-legal",       label: "AI Legal Autopilot",     to: "/admin/ai-copilot",        icon: Brain,       area: "vertical", group: null, requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "autonomous-os",  label: "Autonomous Control",     to: "/admin/autonomous-control", icon: Zap,        area: "vertical", group: null, requiredFeature: null, flag: null, visibleToRoles: ["admin", "admin_general"] },
  { key: "subscriptions",  label: "Suscripciones",          to: "/admin/subscriptions",     icon: CreditCard,  area: "vertical", group: null, requiredFeature: null, flag: "ENABLE_SUBSCRIPTIONS_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "plans",          label: "Planes",                 to: "/admin/plans",             icon: Tag,         area: "vertical", group: null, requiredFeature: null, flag: "ENABLE_PLANS_API", visibleToRoles: ["admin", "admin_general"] },
  { key: "notifications",  label: "Notificaciones",         to: "/admin/notifications",     icon: Bell,        area: "vertical", group: null, requiredFeature: null, flag: "ENABLE_NOTIFICATIONS_API", visibleToRoles: ["admin", "admin_general", "socio_comercial", "lawyer"] },
];

// ── Features de las verticales (consumidas por FeatureGate/useEntitlement) ──
// Centraliza qué feature de plan exige cada módulo de Punto Cero Legal.
export const LEGAL_MODULES = [
  { key: "crm",       to: "/dashboard/crm",       requiredFeature: "crm" },
  { key: "clients",   to: "/dashboard/clients",   requiredFeature: "crm" },
  { key: "cases",     to: "/dashboard/cases",     requiredFeature: "cases" },
  { key: "agenda",    to: "/dashboard/agenda",    requiredFeature: "agenda" },
  { key: "ai",        to: "/dashboard/ai",        requiredFeature: "ai" },
  { key: "documents", to: "/dashboard/documents", requiredFeature: "documents" },
  { key: "invoices",  to: "/dashboard/invoices",  requiredFeature: "billing" },
  { key: "meetings",  to: "/dashboard/meetings",  requiredFeature: "video" },
];

/** Módulos del Sidebar del OS (en orden). Solo los de area="os" aparecen. */
export function getOsModules() {
  return MODULE_REGISTRY.filter((m) => m.area === "os");
}

/** Busca un módulo por su ruta. */
export function getModuleByPath(path) {
  return [...MODULE_REGISTRY, ...LEGAL_MODULES].find((m) => m.to === path) || null;
}
