import { useLocation, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import {
  FileText, Download, Loader2, AlertCircle, CheckCircle,
  AlertTriangle, ChevronLeft, User, Activity
} from 'lucide-react'
import { generateReport } from '../api/client'

const RISK_CONFIG = {
  Low:    { color: 'text-green-600',  bg: 'bg-green-50',  border: 'border-green-200', icon: CheckCircle,     label: 'Low Risk'    },
  Medium: { color: 'text-orange-600', bg: 'bg-orange-50', border: 'border-orange-200',icon: AlertTriangle,   label: 'Medium Risk' },
  High:   { color: 'text-red-600',    bg: 'bg-red-50',    border: 'border-red-200',   icon: AlertCircle,     label: 'High Risk'   },
}

function Stat({ label, value, sub }) {
  return (
    <div className="p-4 bg-gray-50 rounded-xl">
      <p className="text-xs text-gray-500 mb-0.5">{label}</p>
      <p className="text-xl font-bold text-gray-800">{value}</p>
      {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
    </div>
  )
}

function Badge({ label, color }) {
  const colors = {
    red:    'bg-red-100 text-red-700',
    green:  'bg-green-100 text-green-700',
    blue:   'bg-blue-100 text-blue-700',
    orange: 'bg-orange-100 text-orange-700',
    gray:   'bg-gray-100 text-gray-600',
  }
  return (
    <span className={`inline-block px-3 py-1 rounded-full text-xs font-medium ${colors[color] || colors.gray}`}>
      {label}
    </span>
  )
}

export default function ReportPage() {
  const { state }  = useLocation()
  const navigate   = useNavigate()
  const [downloading, setDownloading] = useState(false)
  const [dlError, setDlError]         = useState(null)

  if (!state) {
    return (
      <div className="max-w-2xl mx-auto px-6 py-20 text-center">
        <AlertCircle size={48} className="text-gray-300 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-700 mb-2">No Report Data</h2>
        <p className="text-gray-400 mb-6">Please complete an analysis first.</p>
        <button onClick={() => navigate('/')} className="btn-primary">Go Home</button>
      </div>
    )
  }

  const { patientInfo, imageResult, tabularResult, symptoms = [] } = state

  const binary   = tabularResult?.binary   || {}
  const severity = tabularResult?.severity || {}
  const riskLevel = severity.risk_level || null
  const riskCfg   = RISK_CONFIG[riskLevel] || RISK_CONFIG.Low

  const downloadPdf = async () => {
    setDownloading(true)
    setDlError(null)
    try {
      const blob = await generateReport({
        patient_info:   patientInfo,
        image_result:   imageResult   || null,
        tabular_result: tabularResult || null,
        symptoms,
      })
      const url = URL.createObjectURL(blob)
      const a   = document.createElement('a')
      a.href    = url
      a.download = `LungGuard_Report_${(patientInfo?.name || 'Patient').replace(/\s+/g, '_')}.pdf`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setDlError('Failed to generate PDF. Is the backend running?')
    } finally {
      setDownloading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-10">

      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <button onClick={() => navigate(-1)} className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-2">
            <ChevronLeft size={16} /> Back
          </button>
          <h1 className="text-3xl font-bold text-navy-700">Assessment Report</h1>
          <p className="text-gray-500 text-sm mt-1">AI-generated lung cancer risk report</p>
        </div>
        <div className="flex gap-3">
          <button onClick={downloadPdf} disabled={downloading} className="btn-primary">
            {downloading
              ? <><Loader2 size={16} className="animate-spin" /> Generating...</>
              : <><Download size={16} /> Download PDF</>}
          </button>
        </div>
      </div>

      {dlError && (
        <div className="flex items-center gap-2 p-4 bg-red-50 border border-red-100 rounded-xl text-red-700 text-sm mb-6">
          <AlertCircle size={16} /> {dlError}
        </div>
      )}

      <div className="space-y-6">

        {/* Patient Information */}
        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <User size={18} className="text-navy-700" />
            <h2 className="font-bold text-navy-700">Patient Information</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Stat label="Name"   value={patientInfo?.name   || 'N/A'} />
            <Stat label="Age"    value={patientInfo?.age    || 'N/A'} />
            <Stat label="Gender" value={patientInfo?.gender === 'M' ? 'Male' : 'Female'} />
            <Stat label="Date of Birth" value={patientInfo?.date_of_birth || 'N/A'} />
          </div>
        </div>

        {/* CT Scan Results */}
        {imageResult && (
          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <Activity size={18} className="text-blue-600" />
              <h2 className="font-bold text-navy-700">CT Scan Analysis</h2>
            </div>

            <div className={`flex items-center gap-4 p-5 rounded-xl mb-5 ${
              imageResult.is_cancer ? 'bg-red-50 border border-red-200' : 'bg-green-50 border border-green-200'
            }`}>
              {imageResult.is_cancer
                ? <AlertCircle size={32} className="text-red-500 shrink-0" />
                : <CheckCircle size={32} className="text-green-500 shrink-0" />}
              <div>
                <p className={`text-xl font-bold ${imageResult.is_cancer ? 'text-red-700' : 'text-green-700'}`}>
                  {imageResult.is_cancer ? 'Cancer Detected' : 'No Cancer Detected'}
                </p>
                <p className="text-sm text-gray-500 mt-0.5">
                  {imageResult.predicted_class.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-5">
              <Stat label="Confidence"       value={`${(imageResult.confidence * 100).toFixed(1)}%`} />
              <Stat label="Cancer Probability" value={`${(imageResult.cancer_probability * 100).toFixed(1)}%`} />
              <Stat label="Model"            value="EfficientNet-B0" sub="Transfer Learning" />
            </div>

            {imageResult.probabilities && (
              <div>
                <p className="text-sm font-semibold text-gray-600 mb-3">Class Probabilities</p>
                <div className="space-y-2">
                  {Object.entries(imageResult.probabilities).map(([cls, prob]) => (
                    <div key={cls} className="flex items-center gap-3">
                      <span className="text-sm text-gray-600 w-48">
                        {cls.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                      </span>
                      <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-blue-500 rounded-full"
                          style={{ width: `${prob * 100}%` }}
                        />
                      </div>
                      <span className="text-sm font-medium text-gray-700 w-12 text-right">
                        {(prob * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Risk Factor Analysis */}
        {tabularResult && (
          <div className="card">
            <div className="flex items-center gap-2 mb-4">
              <FileText size={18} className="text-purple-600" />
              <h2 className="font-bold text-navy-700">Risk Factor Analysis</h2>
            </div>

            {riskLevel && (
              <div className={`flex items-center gap-4 p-5 rounded-xl mb-5 ${riskCfg.bg} border ${riskCfg.border}`}>
                <riskCfg.icon size={32} className={`${riskCfg.color} shrink-0`} />
                <div>
                  <p className={`text-xl font-bold ${riskCfg.color}`}>{riskCfg.label}</p>
                  <p className="text-sm text-gray-500 mt-0.5">
                    Confidence: {((severity.confidence || 0) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            )}

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-5">
              <Stat label="Prediction"        value={binary.prediction       || 'N/A'} />
              <Stat label="Cancer Probability" value={`${((binary.cancer_probability || 0) * 100).toFixed(1)}%`} />
              <Stat label="Risk Level"        value={severity.risk_level     || 'N/A'} />
              <Stat label="Assessment Confidence" value={`${((severity.confidence || 0) * 100).toFixed(1)}%`} />
            </div>

            {severity.probabilities && (
              <div className="mb-5">
                <p className="text-sm font-semibold text-gray-600 mb-3">Risk Level Distribution</p>
                <div className="space-y-2">
                  {Object.entries(severity.probabilities).map(([level, prob]) => {
                    const cfg = RISK_CONFIG[level]
                    return (
                      <div key={level} className="flex items-center gap-3">
                        <span className={`text-sm font-medium w-20 ${cfg?.color || 'text-gray-600'}`}>{level}</span>
                        <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                          <div
                            className={`h-full rounded-full ${
                              level === 'High' ? 'bg-red-500'
                              : level === 'Medium' ? 'bg-orange-500' : 'bg-green-500'
                            }`}
                            style={{ width: `${prob * 100}%` }}
                          />
                        </div>
                        <span className="text-sm font-medium text-gray-700 w-12 text-right">
                          {(prob * 100).toFixed(1)}%
                        </span>
                      </div>
                    )
                  })}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Symptoms */}
        {symptoms.length > 0 && (
          <div className="card">
            <h2 className="font-bold text-navy-700 mb-4">Reported Symptoms</h2>
            <div className="flex flex-wrap gap-2">
              {symptoms.map(s => <Badge key={s} label={s} color="blue" />)}
            </div>
          </div>
        )}

        {/* Recommendations */}
        <div className="card border-l-4 border-green-500">
          <h2 className="font-bold text-navy-700 mb-4">Prevention & Recommendations</h2>
          <div className="space-y-2">
            {getRecommendations(imageResult, tabularResult).map((rec, i) => (
              <div key={i} className="flex gap-3 p-3 rounded-lg hover:bg-gray-50 transition">
                <span className="w-6 h-6 rounded-full bg-green-100 text-green-700 text-xs font-bold
                                 flex items-center justify-center shrink-0 mt-0.5">{i + 1}</span>
                <p className="text-sm text-gray-700">{rec}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Disclaimer */}
        <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-xl text-xs text-yellow-800">
          <strong>Medical Disclaimer:</strong> This report is generated by an AI system for informational
          purposes only and does not constitute a medical diagnosis. Always consult a qualified
          healthcare professional for any medical concerns.
        </div>

      </div>
    </div>
  )
}

function getRecommendations(imageResult, tabularResult) {
  const isCanc  = imageResult?.is_cancer
  const hasCan  = tabularResult?.binary?.has_cancer
  const risk    = tabularResult?.severity?.risk_level

  if (isCanc || hasCan) return [
    'Immediately consult a pulmonologist or oncologist for professional evaluation.',
    'Schedule a biopsy or PET-CT scan for definitive diagnosis.',
    'Avoid smoking and all secondhand smoke exposure completely.',
    'Inform close family members — consider genetic screening.',
    'Follow up with repeat imaging every 3 months as advised by your physician.',
    'Discuss treatment options with your oncologist.',
  ]
  if ((risk || '').toLowerCase() === 'medium') return [
    'Schedule a low-dose CT (LDCT) screening within 6 months.',
    'Quit smoking immediately if applicable.',
    'Reduce exposure to air pollution, dust, and occupational hazards.',
    'Maintain a diet rich in antioxidants.',
    'Exercise regularly — at least 150 minutes per week.',
    'Report any worsening respiratory symptoms promptly to your doctor.',
  ]
  return [
    'Continue annual screenings if you are 50+ years old with smoking history.',
    'Maintain a smoke-free lifestyle.',
    'Stay physically active and maintain a healthy weight.',
    'Eat a balanced diet with plenty of fruits and vegetables.',
    'Report any new respiratory symptoms to your doctor promptly.',
  ]
}
