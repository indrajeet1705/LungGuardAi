import { useNavigate } from 'react-router-dom'
import { Image, ClipboardList, Shield, Zap, FileText, ChevronRight } from 'lucide-react'

const features = [
  { icon: Image,         title: 'CT Scan Analysis',    desc: 'Upload a lung CT scan image and get instant AI-powered cancer detection across 4 cancer types.' },
  { icon: ClipboardList, title: 'Risk Assessment',      desc: 'Answer questions about lifestyle, symptoms, and history to evaluate your personal lung cancer risk.' },
  { icon: FileText,      title: 'Medical Report',       desc: 'Receive a detailed PDF report with diagnosis, risk metrics, and personalised prevention recommendations.' },
  { icon: Shield,        title: 'Clinically Informed',  desc: 'Models trained on real clinical datasets — CT scans and patient health surveys.' },
  { icon: Zap,           title: 'Instant Results',      desc: 'Get predictions in seconds with confidence scores and probability breakdowns.' },
]

export default function Home() {
  const navigate = useNavigate()
  return (
    <div className="max-w-5xl mx-auto px-6 py-12">

      {/* Hero */}
      <div className="text-center mb-14">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 bg-blue-50 text-blue-700
                        rounded-full text-sm font-medium mb-6 border border-blue-100">
          <span className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
          AI-Powered Lung Cancer Detection
        </div>
        <h1 className="text-4xl md:text-5xl font-extrabold text-navy-700 mb-4 leading-tight">
          Early Detection<br />
          <span className="text-blue-600">Saves Lives</span>
        </h1>
        <p className="text-gray-500 text-lg max-w-xl mx-auto mb-8">
          LungGuard AI combines deep learning CT scan analysis with clinical risk factor
          assessment to give you a comprehensive lung cancer risk report.
        </p>
        <div className="flex flex-wrap justify-center gap-4">
          <button onClick={() => navigate('/image-detection')} className="btn-primary text-base px-8 py-3.5">
            Analyse CT Scan <ChevronRight size={18} />
          </button>
          <button onClick={() => navigate('/risk-assessment')} className="btn-secondary text-base px-8 py-3.5">
            Check Risk Factors
          </button>
        </div>
      </div>

      {/* Feature grid */}
      <div className="grid md:grid-cols-3 gap-5 mb-14">
        {features.map(({ icon: Icon, title, desc }) => (
          <div key={title} className="card hover:shadow-md transition-shadow">
            <div className="w-10 h-10 rounded-xl bg-blue-50 flex items-center justify-center mb-4">
              <Icon size={20} className="text-blue-600" />
            </div>
            <h3 className="font-semibold text-navy-700 mb-1">{title}</h3>
            <p className="text-gray-500 text-sm leading-relaxed">{desc}</p>
          </div>
        ))}
      </div>

      {/* CTA cards */}
      <div className="grid md:grid-cols-2 gap-6">
        <div
          onClick={() => navigate('/image-detection')}
          className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-blue-600 to-blue-800
                     text-white p-8 cursor-pointer hover:shadow-xl transition-shadow group"
        >
          <div className="absolute -right-6 -top-6 w-32 h-32 bg-white/10 rounded-full" />
          <div className="absolute -right-2 bottom-0 w-20 h-20 bg-white/5 rounded-full" />
          <Image size={36} className="mb-4 opacity-90" />
          <h2 className="text-xl font-bold mb-2">CT Scan Analysis</h2>
          <p className="text-blue-100 text-sm mb-4">
            Upload your lung CT scan and detect adenocarcinoma, large cell carcinoma,
            squamous cell carcinoma, or confirm normal tissue.
          </p>
          <span className="inline-flex items-center gap-1 text-sm font-semibold group-hover:gap-2 transition-all">
            Start Analysis <ChevronRight size={16} />
          </span>
        </div>

        <div
          onClick={() => navigate('/risk-assessment')}
          className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-purple-600 to-purple-800
                     text-white p-8 cursor-pointer hover:shadow-xl transition-shadow group"
        >
          <div className="absolute -right-6 -top-6 w-32 h-32 bg-white/10 rounded-full" />
          <ClipboardList size={36} className="mb-4 opacity-90" />
          <h2 className="text-xl font-bold mb-2">Risk Assessment</h2>
          <p className="text-purple-100 text-sm mb-4">
            Answer questions about smoking, lifestyle, environmental exposure, and symptoms
            to get your personalised risk score — Low, Medium, or High.
          </p>
          <span className="inline-flex items-center gap-1 text-sm font-semibold group-hover:gap-2 transition-all">
            Assess My Risk <ChevronRight size={16} />
          </span>
        </div>
      </div>

      {/* Disclaimer */}
      <p className="text-center text-xs text-gray-400 mt-10 max-w-2xl mx-auto">
        LungGuard AI is for informational purposes only. It is not a medical device and
        does not provide clinical diagnosis. Always consult a qualified healthcare professional.
      </p>
    </div>
  )
}
