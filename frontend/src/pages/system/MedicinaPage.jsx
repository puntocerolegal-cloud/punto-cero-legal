import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Stethoscope, HeartPulse, Activity, Calendar, Users, UserPlus, FileText,
  MessageSquare, Building2, Brain, Globe, ClipboardList, ShieldCheck,
  Sparkles, ArrowRight, CheckCircle, Menu, X, Mail, Instagram, Facebook,
} from 'lucide-react';
import VerticalSwitcher from '../../components/VerticalSwitcher';

// =====================================================================
// Punto Cero Medicina — Página del ecosistema Punto Cero System.
// Reutiliza el lenguaje visual de Punto Cero Legal (navy + glass +
// framer-motion) adaptado al contexto médico (acentos teal/cyan/emerald).
// No modifica ninguna página existente.
// =====================================================================

const NAV_LINKS = [
  { href: '#nosotros', label: 'Nosotros' },
  { href: '#herramientas', label: 'Herramientas' },
  { href: '#beneficios', label: 'Beneficios' },
  { href: '#planes', label: 'Planes' },
  { href: '#comunidad', label: 'Comunidad' },
];

const ABOUT = [
  { icon: Users, title: 'Comunidad profesional', desc: 'Una red de médicos, clínicas y especialistas que crecen y colaboran juntos.', color: '#14b8a6' },
  { icon: Activity, title: 'Tecnología', desc: 'Infraestructura moderna, segura y escalable para tu práctica médica.', color: '#06b6d4' },
  { icon: ClipboardList, title: 'Organización', desc: 'Centraliza pacientes, agenda y documentos en un solo lugar ordenado.', color: '#3b82f6' },
  { icon: HeartPulse, title: 'Crecimiento profesional', desc: 'Herramientas y presencia digital para expandir tu consulta.', color: '#10b981' },
];

const TOOLS = [
  { icon: Calendar, title: 'Agenda', desc: 'Gestiona citas, turnos y recordatorios de forma inteligente y sin dobles reservas.', color: '#14b8a6' },
  { icon: UserPlus, title: 'Pacientes', desc: 'Historial clínico, seguimiento y datos de contacto organizados y seguros.', color: '#06b6d4' },
  { icon: FileText, title: 'Documentos', desc: 'Recetas, informes y estudios generados y almacenados en un solo lugar.', color: '#3b82f6' },
  { icon: MessageSquare, title: 'Comunicación', desc: 'Mantente en contacto con tus pacientes por canales integrados y directos.', color: '#8b5cf6' },
  { icon: Building2, title: 'Gestión profesional', desc: 'Administra tu clínica o consultorio, equipo y operación diaria con claridad.', color: '#10b981' },
  { icon: Brain, title: 'IA futura', desc: 'Asistencia inteligente para notas, resúmenes y apoyo clínico (próximamente).', color: '#f59e0b', soon: true },
];

const BENEFITS = [
  { icon: Stethoscope, title: 'Gestión de pacientes', desc: 'Toda la información clínica de cada paciente, ordenada y accesible cuando la necesitas.', color: '#14b8a6' },
  { icon: ClipboardList, title: 'Organización clínica', desc: 'Agenda, documentos y operación de tu consulta bajo un mismo sistema integrado.', color: '#06b6d4' },
  { icon: Globe, title: 'Presencia digital', desc: 'Una identidad profesional online que proyecta confianza y atrae nuevos pacientes.', color: '#10b981' },
];

const PLANS = [
  {
    name: 'Profesional', price: '$19', period: '/mes', highlight: false, plan: 'medico_pro',
    desc: 'Para médicos independientes.',
    features: ['Agenda y citas', 'Hasta 300 pacientes', 'Documentos y recetas', 'Comunicación con pacientes'],
  },
  {
    name: 'Clínica', price: '$49', period: '/mes', highlight: true, plan: 'clinica',
    desc: 'Para clínicas y consultorios en crecimiento.',
    features: ['Todo lo del plan Profesional', 'Pacientes ilimitados', 'Hasta 10 profesionales', 'Gestión de clínica y equipo', 'Reportes y estadísticas'],
  },
  {
    name: 'Grupo médico', price: 'A medida', period: '', highlight: false, plan: 'grupo',
    desc: 'Para hospitales y redes médicas.',
    features: ['Todo lo del plan Clínica', 'Profesionales ilimitados', 'Infraestructura dedicada', 'Soporte prioritario e integraciones'],
  },
];

function MedicinaHeader() {
  const [open, setOpen] = useState(false);
  return (
    <header className="fixed top-0 left-0 right-0 z-50 backdrop-blur-md bg-[#0f172a]/80 border-b border-white/10">
      <div className="container mx-auto px-6 h-20 flex items-center justify-between">
        <a href="#top" className="flex items-center gap-3">
          <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-[#14b8a6] to-[#06b6d4] flex items-center justify-center shadow-[0_0_25px_rgba(20,184,166,0.5)]">
            <HeartPulse className="w-6 h-6 text-white" />
          </div>
          <span className="text-white font-bold text-lg leading-tight">
            Punto Cero <span className="bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] bg-clip-text text-transparent">Medicina</span>
          </span>
        </a>

        <nav className="hidden lg:flex items-center gap-8">
          {NAV_LINKS.map((l) => (
            <a key={l.href} href={l.href} className="text-white/70 hover:text-white text-sm font-medium transition-colors">{l.label}</a>
          ))}
          <VerticalSwitcher current="medicina" accent="#14b8a6" />
          <Link to="/register?vertical=medicina" className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] text-white text-sm font-bold hover:shadow-[0_0_25px_rgba(20,184,166,0.5)] transition-all">
            Crear mi espacio
          </Link>
        </nav>

        <div className="flex items-center gap-2 lg:hidden">
          <VerticalSwitcher current="medicina" accent="#14b8a6" />
          <button className="text-white" onClick={() => setOpen((v) => !v)} aria-label="Menú">
            {open ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>
      </div>

      {open && (
        <div className="lg:hidden border-t border-white/10 bg-[#0f172a]/95 backdrop-blur-md px-6 py-4 space-y-3">
          {NAV_LINKS.map((l) => (
            <a key={l.href} href={l.href} onClick={() => setOpen(false)} className="block text-white/80 hover:text-white py-1">{l.label}</a>
          ))}
          <Link to="/register?vertical=medicina" className="block text-center px-5 py-3 rounded-xl bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] text-white font-bold">
            Crear mi espacio profesional
          </Link>
        </div>
      )}
    </header>
  );
}

function SectionTitle({ eyebrow, lead, accent, subtitle }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6 }}
      className="text-center max-w-3xl mx-auto mb-14"
    >
      {eyebrow && (
        <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/10 border border-white/15 text-[#14b8a6] text-xs font-bold uppercase tracking-[0.25em] mb-5">
          {eyebrow}
        </span>
      )}
      <h2 className="text-3xl md:text-5xl font-extrabold text-white leading-tight tracking-tight">
        {lead} <span className="bg-gradient-to-r from-[#14b8a6] via-[#06b6d4] to-[#10b981] bg-clip-text text-transparent">{accent}</span>
      </h2>
      {subtitle && <p className="text-lg text-white/70 mt-5 leading-relaxed font-light">{subtitle}</p>}
    </motion.div>
  );
}

export default function MedicinaPage() {
  useEffect(() => {
    document.title = 'Punto Cero Medicina — Espacio profesional para médicos y clínicas';
  }, []);

  return (
    <div id="top" className="min-h-screen bg-[#0f172a] text-white overflow-x-hidden">
      <MedicinaHeader />

      {/* ===== HERO ===== */}
      <section className="relative pt-32 pb-20 px-6 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-[#0b1220] via-[#0f172a] to-[#0b1220]" />
        <div className="absolute inset-0 bg-cover bg-center opacity-[0.16]" style={{ backgroundImage: "url('https://images.unsplash.com/photo-1622253692010-333f2da6031d?crop=entropy&cs=srgb&fm=jpg&q=85&w=1800')" }} aria-hidden="true" />
        <div className="absolute inset-0 bg-gradient-to-b from-[#0f172a]/80 via-[#0f172a]/72 to-[#0f172a]" />
        <motion.div aria-hidden="true" animate={{ y: [0, -25, 0], opacity: [0.4, 0.7, 0.4] }} transition={{ repeat: Infinity, duration: 8, ease: 'easeInOut' }} className="absolute top-10 right-10 w-96 h-96 bg-[#14b8a6]/20 rounded-full blur-3xl pointer-events-none" />
        <motion.div aria-hidden="true" animate={{ y: [0, 25, 0], opacity: [0.4, 0.7, 0.4] }} transition={{ repeat: Infinity, duration: 10, ease: 'easeInOut' }} className="absolute bottom-0 left-10 w-96 h-96 bg-[#3b82f6]/15 rounded-full blur-3xl pointer-events-none" />

        <div className="container mx-auto relative z-10 grid lg:grid-cols-2 gap-12 items-center">
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/10 border border-white/15 text-[#14b8a6] text-xs font-bold uppercase tracking-[0.25em] mb-6">
              <Sparkles className="w-4 h-4" /> Punto Cero System
            </span>
            <h1 className="text-4xl md:text-5xl lg:text-6xl font-extrabold leading-[1.08] tracking-tight mb-6">
              Punto Cero <span className="bg-gradient-to-r from-[#14b8a6] via-[#06b6d4] to-[#10b981] bg-clip-text text-transparent">Medicina</span>
            </h1>
            <p className="text-lg md:text-xl text-white/75 leading-relaxed mb-8 max-w-xl font-light">
              El espacio profesional para médicos, clínicas y especialistas dentro del ecosistema Punto Cero System.
            </p>
            <div className="flex flex-wrap items-center gap-4">
              <Link
                to="/register?vertical=medicina"
                data-testid="cta-hero-medicina"
                className="relative inline-flex items-center px-8 py-4 rounded-2xl bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] text-white font-bold text-lg overflow-hidden group shadow-[0_0_40px_rgba(20,184,166,0.45)]"
              >
                <span className="absolute top-0 left-[-60%] h-full w-1/3 bg-white/40 skew-x-[-20deg] blur-md group-hover:left-[140%] transition-all duration-700 ease-out pointer-events-none" />
                <span className="relative flex items-center">Crear mi espacio profesional <ArrowRight className="w-5 h-5 ml-2" /></span>
              </Link>
              <a href="#herramientas" className="inline-flex items-center px-6 py-4 rounded-2xl border border-white/15 text-white/85 font-semibold hover:bg-white/5 transition-all">
                Ver herramientas
              </a>
            </div>
          </motion.div>

          {/* Visual médico (glass, sin fotos externas) */}
          <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.7, delay: 0.1 }} className="relative">
            <div className="relative rounded-3xl border border-white/10 backdrop-blur-xl bg-white/[0.04] p-8 shadow-[0_25px_80px_-20px_rgba(0,0,0,0.7)]">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-[#14b8a6] to-[#06b6d4] flex items-center justify-center">
                    <Stethoscope className="w-6 h-6 text-white" />
                  </div>
                  <div>
                    <div className="text-white font-bold leading-tight">Panel del profesional</div>
                    <div className="text-white/50 text-xs">Consulta · Hoy</div>
                  </div>
                </div>
                <span className="px-3 py-1 rounded-full bg-[#10b981]/15 border border-[#10b981]/30 text-[#10b981] text-xs font-semibold">En línea</span>
              </div>
              <div className="grid grid-cols-2 gap-4 mb-4">
                {[
                  { icon: Calendar, k: 'Citas hoy', v: '12', c: '#14b8a6' },
                  { icon: UserPlus, k: 'Pacientes', v: '340', c: '#06b6d4' },
                  { icon: FileText, k: 'Documentos', v: '58', c: '#3b82f6' },
                  { icon: Activity, k: 'Seguimientos', v: '9', c: '#10b981' },
                ].map((s) => (
                  <div key={s.k} className="rounded-2xl bg-white/[0.05] border border-white/10 p-4">
                    <s.icon className="w-5 h-5 mb-2" style={{ color: s.c }} />
                    <div className="text-2xl font-black text-white leading-none">{s.v}</div>
                    <div className="text-white/50 text-xs mt-1">{s.k}</div>
                  </div>
                ))}
              </div>
              <div className="rounded-2xl bg-gradient-to-r from-[#14b8a6]/15 to-[#06b6d4]/10 border border-[#14b8a6]/25 p-4 flex items-center gap-3">
                <HeartPulse className="w-5 h-5 text-[#14b8a6]" />
                <span className="text-white/80 text-sm">Todo tu consultorio, en un solo lugar.</span>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* ===== QUIÉNES SOMOS ===== */}
      <section id="nosotros" className="relative py-20 px-6">
        <div className="container mx-auto">
          <SectionTitle
            eyebrow="Quiénes somos"
            lead="Una comunidad médica"
            accent="conectada."
            subtitle="Punto Cero Medicina reúne comunidad profesional, tecnología, organización y crecimiento en una sola plataforma."
          />
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {ABOUT.map((a, i) => (
              <motion.div
                key={a.title}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: i * 0.08 }}
                className="group rounded-3xl border border-white/10 backdrop-blur-xl bg-white/[0.04] p-7 hover:border-white/25 hover:bg-white/[0.07] transition-all duration-300"
              >
                <div className="w-14 h-14 rounded-2xl flex items-center justify-center mb-5 border" style={{ background: `${a.color}1f`, borderColor: `${a.color}55` }}>
                  <a.icon className="w-7 h-7" style={{ color: a.color }} />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">{a.title}</h3>
                <p className="text-white/65 text-sm leading-relaxed">{a.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ===== HERRAMIENTAS ===== */}
      <section id="herramientas" className="relative py-20 px-6">
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-[#0b1220]/60 to-transparent" />
        <div className="absolute inset-0 bg-cover bg-center opacity-[0.07]" style={{ backgroundImage: "url('https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?crop=entropy&cs=srgb&fm=jpg&q=85&w=1800')" }} aria-hidden="true" />
        <div className="container mx-auto relative z-10">
          <SectionTitle
            eyebrow="Herramientas"
            lead="Todo lo que tu práctica"
            accent="necesita."
            subtitle="Un ecosistema de herramientas profesionales diseñadas para el día a día médico."
          />
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {TOOLS.map((t, i) => (
              <motion.div
                key={t.title}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: i * 0.06 }}
                className="group relative rounded-3xl border border-white/10 backdrop-blur-xl bg-white/[0.04] p-7 hover:border-white/25 hover:bg-white/[0.07] transition-all duration-300 overflow-hidden"
              >
                <div className="absolute -right-6 -top-6 w-24 h-24 rounded-full blur-2xl opacity-40 group-hover:opacity-70 transition-opacity" style={{ background: t.color }} />
                <div className="relative">
                  <div className="w-14 h-14 rounded-2xl flex items-center justify-center mb-5 border" style={{ background: `${t.color}1f`, borderColor: `${t.color}55` }}>
                    <t.icon className="w-7 h-7" style={{ color: t.color }} />
                  </div>
                  <div className="flex items-center gap-2 mb-2">
                    <h3 className="text-xl font-bold text-white">{t.title}</h3>
                    {t.soon && <span className="px-2 py-0.5 rounded-full bg-[#f59e0b]/15 border border-[#f59e0b]/30 text-[#f59e0b] text-[10px] font-bold uppercase tracking-wide">Próximamente</span>}
                  </div>
                  <p className="text-white/65 text-sm leading-relaxed">{t.desc}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ===== BENEFICIOS ===== */}
      <section id="beneficios" className="relative py-20 px-6">
        <div className="container mx-auto">
          <SectionTitle
            eyebrow="Beneficios"
            lead="Más orden, más"
            accent="tiempo para cuidar."
            subtitle="Optimiza tu operación y dedica tu energía a lo que realmente importa: tus pacientes."
          />
          <div className="grid md:grid-cols-3 gap-6">
            {BENEFITS.map((b, i) => (
              <motion.div
                key={b.title}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: i * 0.08 }}
                className="rounded-3xl border p-8 backdrop-blur-xl"
                style={{ background: `linear-gradient(135deg, ${b.color}14, rgba(15,23,42,0.5))`, borderColor: `${b.color}44` }}
              >
                <div className="w-16 h-16 rounded-2xl flex items-center justify-center mb-6 border" style={{ background: `${b.color}1f`, borderColor: `${b.color}66` }}>
                  <b.icon className="w-8 h-8" style={{ color: b.color }} />
                </div>
                <h3 className="text-2xl font-bold text-white mb-3">{b.title}</h3>
                <p className="text-white/70 leading-relaxed">{b.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ===== PLANES MÉDICOS ===== */}
      <section id="planes" className="relative py-20 px-6">
        <div className="container mx-auto">
          <SectionTitle
            eyebrow="Planes"
            lead="Planes para médicos"
            accent="y clínicas."
            subtitle="Elige el plan que se adapta a tu práctica. Comienza hoy y escala cuando lo necesites."
          />
          <div className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto items-stretch">
            {PLANS.map((p, i) => (
              <motion.div
                key={p.name}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: i * 0.08 }}
                className={`relative rounded-3xl border p-8 flex flex-col ${p.highlight ? 'border-[#14b8a6]/50 bg-gradient-to-b from-[#14b8a6]/12 to-white/[0.03] shadow-[0_0_50px_-15px_rgba(20,184,166,0.6)]' : 'border-white/10 bg-white/[0.04]'} backdrop-blur-xl`}
              >
                {p.highlight && (
                  <span className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 rounded-full bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] text-white text-xs font-bold uppercase tracking-wider">Más popular</span>
                )}
                <h3 className="text-xl font-bold text-white mb-1">{p.name}</h3>
                <p className="text-white/55 text-sm mb-5">{p.desc}</p>
                <div className="flex items-end gap-1 mb-6">
                  <span className="text-4xl font-black bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] bg-clip-text text-transparent leading-none">{p.price}</span>
                  {p.period && <span className="text-white/50 text-sm mb-1">{p.period}</span>}
                </div>
                <ul className="space-y-3 mb-8 flex-1">
                  {p.features.map((f) => (
                    <li key={f} className="flex items-start gap-2.5 text-white/75 text-sm">
                      <CheckCircle className="w-4 h-4 text-[#10b981] mt-0.5 flex-shrink-0" />
                      <span>{f}</span>
                    </li>
                  ))}
                </ul>
                <Link
                  to={`/register?vertical=medicina&plan=${p.plan}`}
                  className={`w-full text-center px-6 py-3.5 rounded-2xl font-bold transition-all ${p.highlight ? 'bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] text-white hover:shadow-[0_0_30px_rgba(20,184,166,0.5)]' : 'border border-white/20 text-white hover:bg-white/5'}`}
                >
                  Crear mi espacio
                </Link>
              </motion.div>
            ))}
          </div>
          <p className="text-center text-white/40 text-xs mt-6">Precios de referencia · Puedes cambiar o cancelar tu plan cuando quieras.</p>
        </div>
      </section>

      {/* ===== COMUNIDAD ===== */}
      <section id="comunidad" className="relative py-24 px-6 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-[#0a0e1a] via-[#0f172a] to-[#0a0e1a]" />
        <div className="absolute inset-0 bg-cover bg-center opacity-[0.12]" style={{ backgroundImage: "url('https://images.unsplash.com/photo-1631217868264-e5b90bb7e133?crop=entropy&cs=srgb&fm=jpg&q=85&w=1800')" }} aria-hidden="true" />
        <div className="absolute inset-0 bg-[#0f172a]/70" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[60%] h-64 bg-[#14b8a6]/10 blur-3xl pointer-events-none" />
        <div className="container mx-auto relative z-10">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="max-w-4xl mx-auto text-center rounded-3xl border border-white/10 backdrop-blur-xl bg-white/[0.04] p-10 md:p-14"
          >
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-[#14b8a6] to-[#06b6d4] flex items-center justify-center mx-auto mb-6 shadow-[0_0_30px_rgba(20,184,166,0.5)]">
              <Globe className="w-8 h-8 text-white" />
            </div>
            <h2 className="text-3xl md:text-5xl font-extrabold text-white leading-tight mb-5">
              Forma parte de una <span className="bg-gradient-to-r from-[#14b8a6] via-[#06b6d4] to-[#10b981] bg-clip-text text-transparent">red profesional internacional.</span>
            </h2>
            <p className="text-lg text-white/70 max-w-2xl mx-auto mb-8 font-light">
              Conecta con médicos, clínicas y especialistas de toda la región dentro del ecosistema Punto Cero System.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3">
              {['Médicos', 'Clínicas', 'Especialistas', 'Consultorios'].map((c) => (
                <span key={c} className="px-4 py-2 rounded-full bg-white/[0.06] border border-white/12 text-sm font-semibold text-white/85">{c}</span>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* ===== CTA FINAL ===== */}
      <section className="relative py-24 px-6 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-[#14b8a6]/15 via-[#0f172a] to-[#06b6d4]/15" />
        <div className="container mx-auto relative z-10 text-center max-w-3xl">
          <motion.div initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.6 }}>
            <h2 className="text-3xl md:text-5xl font-extrabold text-white leading-tight mb-5">
              Tu espacio profesional médico <span className="bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] bg-clip-text text-transparent">comienza hoy.</span>
            </h2>
            <p className="text-lg text-white/70 mb-9 font-light">
              Crea tu cuenta y empieza a organizar tu práctica en minutos.
            </p>
            <Link
              to="/register?vertical=medicina"
              data-testid="cta-final-medicina"
              className="relative inline-flex items-center px-10 py-5 rounded-2xl bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] text-white font-bold text-lg overflow-hidden group shadow-[0_0_40px_rgba(20,184,166,0.5)]"
            >
              <span className="absolute -inset-1 rounded-2xl bg-gradient-to-r from-[#14b8a6] to-[#06b6d4] opacity-50 blur-md animate-pulse pointer-events-none" />
              <span className="absolute top-0 left-[-60%] h-full w-1/3 bg-white/40 skew-x-[-20deg] blur-md group-hover:left-[140%] transition-all duration-700 ease-out pointer-events-none" />
              <span className="relative flex items-center"><Sparkles className="w-5 h-5 mr-2" /> Crear mi espacio profesional <ArrowRight className="w-5 h-5 ml-2" /></span>
            </Link>
            <div className="flex flex-wrap items-center justify-center gap-x-6 gap-y-2 mt-7 text-sm text-white/70">
              <span className="flex items-center gap-2"><CheckCircle className="w-4 h-4 text-[#10b981]" /> Registro inmediato</span>
              <span className="flex items-center gap-2"><ShieldCheck className="w-4 h-4 text-[#10b981]" /> Datos protegidos</span>
              <span className="flex items-center gap-2"><CheckCircle className="w-4 h-4 text-[#10b981]" /> Sin instalaciones</span>
            </div>
          </motion.div>
        </div>
      </section>

      {/* ===== FOOTER ===== */}
      <footer className="relative border-t border-white/10 bg-[#0b1220] px-6 py-12">
        <div className="container mx-auto grid md:grid-cols-3 gap-8 items-center">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#14b8a6] to-[#06b6d4] flex items-center justify-center">
              <HeartPulse className="w-5 h-5 text-white" />
            </div>
            <span className="text-white font-bold">Punto Cero Medicina</span>
          </div>
          <p className="text-white/50 text-sm text-center">
            Parte del ecosistema <span className="text-white/80 font-semibold">Punto Cero System</span>.
          </p>
          <div className="flex items-center justify-center md:justify-end gap-4">
            <a href="mailto:puntocerolegal@gmail.com" className="w-10 h-10 rounded-xl bg-white/5 border border-white/10 flex items-center justify-center text-white/70 hover:text-white hover:border-[#14b8a6] transition-all" aria-label="Correo"><Mail className="w-5 h-5" /></a>
            <a href="#top" className="w-10 h-10 rounded-xl bg-white/5 border border-white/10 flex items-center justify-center text-white/70 hover:text-white hover:border-[#14b8a6] transition-all" aria-label="Instagram"><Instagram className="w-5 h-5" /></a>
            <a href="#top" className="w-10 h-10 rounded-xl bg-white/5 border border-white/10 flex items-center justify-center text-white/70 hover:text-white hover:border-[#14b8a6] transition-all" aria-label="Facebook"><Facebook className="w-5 h-5" /></a>
          </div>
        </div>
        <div className="container mx-auto mt-8 pt-6 border-t border-white/5 text-center text-white/40 text-xs">
          © {new Date().getFullYear()} Punto Cero System · Punto Cero Medicina
        </div>
      </footer>
    </div>
  );
}
