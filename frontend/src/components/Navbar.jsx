import { Link, useLocation } from 'react-router-dom'
import { Activity, Image, ClipboardList, FileText } from 'lucide-react'

const links = [
  { to: '/',                label: 'Home',            icon: Activity },
  { to: '/image-detection', label: 'CT Scan Analysis', icon: Image },
  { to: '/risk-assessment', label: 'Risk Assessment',  icon: ClipboardList },
]

export default function Navbar() {
  const { pathname } = useLocation()
  return (
    <nav className="fixed top-0 inset-x-0 z-50 bg-navy-700 text-white shadow-lg">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 font-bold text-lg tracking-tight">
          <span className="text-2xl">🫁</span>
          <span>LungGuard <span className="text-blue-300">AI</span></span>
        </Link>

        <div className="flex items-center gap-1">
          {links.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium transition
                ${pathname === to
                  ? 'bg-white/15 text-white'
                  : 'text-blue-100 hover:bg-white/10 hover:text-white'}`}
            >
              <Icon size={15} />
              {label}
            </Link>
          ))}
        </div>
      </div>
    </nav>
  )
}
