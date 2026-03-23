import { useState, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Upload, X, Image, AlertCircle, CheckCircle, Loader2, ChevronRight } from 'lucide-react'
import { predictImage } from '../api/client'

const CLASS_LABELS = {
  adenocarcinoma:       { label: 'Adenocarcinoma',        color: 'text-red-600',    bg: 'bg-red-50'    },
  large_cell_carcinoma: { label: 'Large Cell Carcinoma',  color: 'text-orange-600', bg: 'bg-orange-50' },
  squamous_cell_carcinoma:{ label:'Squamous Cell Carcinoma',color:'text-pink-600',  bg: 'bg-pink-50'   },
  normal:               { label: 'Normal (No Cancer)',    color: 'text-green-600',  bg: 'bg-green-50'  },
}

export default function ImageDetection() {
  const navigate = useNavigate()
  const fileRef  = useRef()

  const [file,     setFile]     = useState(null)
  const [preview,  setPreview]  = useState(null)
  const [loading,  setLoading]  = useState(false)
  const [result,   setResult]   = useState(null)
  const [error,    setError]    = useState(null)
  const [dragging, setDragging] = useState(false)

  // Patient info for report
  const [patientName, setPatientName] = useState('')
  const [patientAge,  setPatientAge]  = useState('')
  const [patientGender, setPatientGender] = useState('M')
  const [patientDOB,  setPatientDOB]  = useState('')

  const handleFile = (f) => {
    if (!f) return
    setFile(f)
    setResult(null)
    setError(null)
    const reader = new FileReader()
    reader.onload = (e) => setPreview(e.target.result)
    reader.readAsDataURL(f)
  }

  const onDrop = useCallback((e) => {
    e.preventDefault()
    setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f && f.type.startsWith('image/')) handleFile(f)
  }, [])

  const onDragOver = (e) => { e.preventDefault(); setDragging(true) }
  const onDragLeave = () => setDragging(false)

  const analyse = async () => {
    if (!file) return
    setLoading(true)
    setError(null)
    try {
      const res = await predictImage(file)
      setResult(res.data)
    } catch (e) {
      setError(e.response?.data?.detail || 'Prediction failed. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  const goToReport = () => {
    navigate('/report', {
      state: {
        source: 'image',
        patientInfo: {
          name:          patientName || 'Anonymous',
          age:           parseInt(patientAge) || 0,
          gender:        patientGender,
          date_of_birth: patientDOB,
        },
        imageResult: result,
      },
    })
  }

  const cls = result ? (CLASS_LABELS[result.predicted_class] || { label: result.predicted_class, color: 'text-gray-600', bg: 'bg-gray-50' }) : null

  return (
    <div className="max-w-4xl mx-auto px-6 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-navy-700 mb-1">CT Scan Analysis</h1>
        <p className="text-gray-500">Upload a lung CT scan image for AI-powered cancer detection.</p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Left: upload + patient info */}
        <div className="space-y-5">
          {/* Patient info */}
          <div className="card">
            <p className="section-title">Patient Information</p>
            <div className="grid grid-cols-2 gap-3">
              <div className="col-span-2">
                <label className="label">Full Name</label>
                <input className="input-field" placeholder="e.g. John Smith"
                  value={patientName} onChange={e => setPatientName(e.target.value)} />
              </div>
              <div>
                <label className="label">Age</label>
                <input className="input-field" type="number" placeholder="45"
                  value={patientAge} onChange={e => setPatientAge(e.target.value)} />
              </div>
              <div>
                <label className="label">Gender</label>
                <select className="input-field" value={patientGender} onChange={e => setPatientGender(e.target.value)}>
                  <option value="M">Male</option>
                  <option value="F">Female</option>
                </select>
              </div>
              <div className="col-span-2">
                <label className="label">Date of Birth</label>
                <input className="input-field" type="date"
                  value={patientDOB} onChange={e => setPatientDOB(e.target.value)} />
              </div>
            </div>
          </div>

          {/* Upload zone */}
          <div className="card">
            <p className="section-title">CT Scan Image</p>
            <div
              onDrop={onDrop} onDragOver={onDragOver} onDragLeave={onDragLeave}
              onClick={() => !preview && fileRef.current.click()}
              className={`relative border-2 border-dashed rounded-xl transition-all cursor-pointer
                ${dragging ? 'border-blue-500 bg-blue-50' : 'border-gray-200 hover:border-blue-400 hover:bg-gray-50'}
                ${preview ? 'cursor-default' : ''}`}
            >
              {preview ? (
                <div className="relative">
                  <img src={preview} alt="CT Scan" className="w-full h-56 object-contain rounded-xl bg-black" />
                  <button
                    onClick={(e) => { e.stopPropagation(); setFile(null); setPreview(null); setResult(null) }}
                    className="absolute top-2 right-2 w-8 h-8 bg-white rounded-full shadow flex items-center justify-center hover:bg-red-50"
                  >
                    <X size={14} className="text-gray-600" />
                  </button>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center py-12 px-4 text-center">
                  <Upload size={36} className="text-gray-300 mb-3" />
                  <p className="text-sm font-medium text-gray-600">Drag & drop CT scan here</p>
                  <p className="text-xs text-gray-400 mt-1">or click to browse — PNG, JPG, BMP</p>
                </div>
              )}
            </div>
            <input ref={fileRef} type="file" accept="image/*" className="hidden"
              onChange={e => handleFile(e.target.files[0])} />

            {file && (
              <p className="text-xs text-gray-400 mt-2">
                {file.name} — {(file.size / 1024).toFixed(1)} KB
              </p>
            )}
          </div>

          {error && (
            <div className="flex items-start gap-2 p-4 bg-red-50 border border-red-100 rounded-xl text-red-700 text-sm">
              <AlertCircle size={16} className="mt-0.5 shrink-0" />
              {error}
            </div>
          )}

          <button
            onClick={analyse}
            disabled={!file || loading}
            className="btn-primary w-full justify-center py-3.5"
          >
            {loading
              ? <><Loader2 size={16} className="animate-spin" /> Analysing...</>
              : <><Image size={16} /> Analyse Scan</>}
          </button>
        </div>

        {/* Right: results */}
        <div className="space-y-5">
          {!result && !loading && (
            <div className="card flex flex-col items-center justify-center py-20 text-center">
              <div className="w-16 h-16 rounded-2xl bg-blue-50 flex items-center justify-center mb-4">
                <Image size={28} className="text-blue-400" />
              </div>
              <p className="text-gray-500 text-sm">Upload a CT scan and click<br/><strong>Analyse Scan</strong> to see results.</p>
            </div>
          )}

          {loading && (
            <div className="card flex flex-col items-center justify-center py-20 text-center">
              <Loader2 size={36} className="animate-spin text-blue-500 mb-4" />
              <p className="text-gray-500 text-sm font-medium">Analysing CT scan...</p>
              <p className="text-gray-400 text-xs mt-1">Running EfficientNet-B0 inference</p>
            </div>
          )}

          {result && (
            <>
              {/* Status */}
              <div className={`rounded-2xl p-6 ${result.is_cancer ? 'bg-red-600' : 'bg-green-600'} text-white`}>
                <div className="flex items-center gap-3 mb-2">
                  {result.is_cancer
                    ? <AlertCircle size={24} />
                    : <CheckCircle size={24} />}
                  <span className="text-xl font-bold">
                    {result.is_cancer ? 'Cancer Detected' : 'No Cancer Detected'}
                  </span>
                </div>
                <p className="text-sm opacity-90">
                  Confidence: <strong>{(result.confidence * 100).toFixed(1)}%</strong>
                </p>
              </div>

              {/* Prediction details */}
              <div className="card">
                <p className="section-title">Prediction Details</p>
                <div className={`flex items-center gap-3 p-4 ${cls.bg} rounded-xl mb-4`}>
                  <div>
                    <p className={`font-bold text-lg ${cls.color}`}>{cls.label}</p>
                    <p className="text-xs text-gray-500">Detected condition</p>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="p-3 bg-gray-50 rounded-xl">
                    <p className="text-xs text-gray-500 mb-1">Cancer Probability</p>
                    <p className="font-bold text-gray-800">{(result.cancer_probability * 100).toFixed(1)}%</p>
                  </div>
                  <div className="p-3 bg-gray-50 rounded-xl">
                    <p className="text-xs text-gray-500 mb-1">Confidence</p>
                    <p className="font-bold text-gray-800">{(result.confidence * 100).toFixed(1)}%</p>
                  </div>
                </div>
              </div>

              {/* Probability breakdown */}
              <div className="card">
                <p className="section-title">Class Probabilities</p>
                <div className="space-y-3">
                  {Object.entries(result.probabilities).map(([cls_name, prob]) => {
                    const info = CLASS_LABELS[cls_name] || { label: cls_name, color: 'text-gray-600' }
                    return (
                      <div key={cls_name}>
                        <div className="flex justify-between text-sm mb-1">
                          <span className={`font-medium ${info.color}`}>{info.label}</span>
                          <span className="text-gray-500">{(prob * 100).toFixed(1)}%</span>
                        </div>
                        <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-blue-500 rounded-full transition-all"
                            style={{ width: `${prob * 100}%` }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>

              {/* Generate report button */}
              <button onClick={goToReport} className="btn-primary w-full justify-center py-3.5">
                Generate Medical Report <ChevronRight size={16} />
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
