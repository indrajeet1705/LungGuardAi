import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ClipboardList, Loader2, ChevronRight, AlertCircle } from 'lucide-react'
import { predictTabular } from '../api/client'

// Toggle (1=No, 2=Yes)
function Toggle({ label, hint, value, onChange }) {
  return (
    <div className="flex items-center justify-between py-2.5 border-b border-gray-50 last:border-0">
      <div>
        <p className="text-sm font-medium text-gray-700">{label}</p>
        {hint && <p className="text-xs text-gray-400">{hint}</p>}
      </div>
      <button
        onClick={() => onChange(value === 2 ? 1 : 2)}
        className={`relative w-11 h-6 rounded-full transition-colors ${value === 2 ? 'bg-blue-600' : 'bg-gray-200'}`}
      >
        <span className={`absolute top-0.5 w-5 h-5 bg-white rounded-full shadow transition-transform
          ${value === 2 ? 'translate-x-5' : 'translate-x-0.5'}`} />
      </button>
    </div>
  )
}

// Scale slider
function Scale({ label, min, max, value, onChange, hint }) {
  return (
    <div className="py-2">
      <div className="flex justify-between items-center mb-1">
        <div>
          <p className="text-sm font-medium text-gray-700">{label}</p>
          {hint && <p className="text-xs text-gray-400">{hint}</p>}
        </div>
        <span className="text-sm font-bold text-blue-600 w-6 text-right">{value}</span>
      </div>
      <input
        type="range" min={min} max={max} value={value}
        onChange={e => onChange(parseInt(e.target.value))}
        className="w-full h-1.5 bg-gray-200 rounded-full appearance-none cursor-pointer accent-blue-600"
      />
      <div className="flex justify-between text-xs text-gray-400 mt-0.5">
        <span>Low ({min})</span><span>High ({max})</span>
      </div>
    </div>
  )
}

export default function RiskAssessment() {
  const navigate = useNavigate()

  // Demographics
  const [name,   setName]   = useState('')
  const [age,    setAge]    = useState(40)
  const [gender, setGender] = useState('M')
  const [dob,    setDob]    = useState('')

  // Survey toggles
  const [smoking,            setSmoking]            = useState(1)
  const [yellowFingers,      setYellowFingers]      = useState(1)
  const [anxiety,            setAnxiety]            = useState(1)
  const [peerPressure,       setPeerPressure]       = useState(1)
  const [chronicDisease,     setChronicDisease]     = useState(1)
  const [fatigue,            setFatigue]            = useState(1)
  const [allergy,            setAllergy]            = useState(1)
  const [wheezing,           setWheezing]           = useState(1)
  const [alcoholConsuming,   setAlcoholConsuming]   = useState(1)
  const [coughing,           setCoughing]           = useState(1)
  const [shortnessOfBreath,  setShortnessOfBreath]  = useState(1)
  const [swallowingDiff,     setSwallowingDiff]     = useState(1)
  const [chestPain,          setChestPain]          = useState(1)

  // Severity scales
  const [airPollution,        setAirPollution]        = useState(1)
  const [dustAllergy,         setDustAllergy]         = useState(1)
  const [occHazard,           setOccHazard]           = useState(1)
  const [geneticRisk,         setGeneticRisk]         = useState(1)
  const [chronicLungDisease,  setChronicLungDisease]  = useState(1)
  const [balancedDiet,        setBalancedDiet]        = useState(4)
  const [obesity,             setObesity]             = useState(1)
  const [passiveSmoker,       setPassiveSmoker]       = useState(1)
  const [coughingBlood,       setCoughingBlood]       = useState(1)
  const [weightLoss,          setWeightLoss]          = useState(1)
  const [clubbingNails,       setClubbingNails]       = useState(1)
  const [frequentCold,        setFrequentCold]        = useState(1)
  const [dryCough,            setDryCough]            = useState(1)
  const [snoring,             setSnoring]             = useState(1)

  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  const handleSubmit = async () => {
    setLoading(true)
    setError(null)
    try {
      const payload = {
        gender, age,
        smoking, yellow_fingers: yellowFingers, anxiety, peer_pressure: peerPressure,
        chronic_disease: chronicDisease, fatigue, allergy, wheezing,
        alcohol_consuming: alcoholConsuming, coughing, shortness_of_breath: shortnessOfBreath,
        swallowing_difficulty: swallowingDiff, chest_pain: chestPain,
        air_pollution: airPollution, dust_allergy: dustAllergy, occ_hazard: occHazard,
        genetic_risk: geneticRisk, chronic_lung_disease: chronicLungDisease,
        balanced_diet: balancedDiet, obesity, passive_smoker: passiveSmoker,
        coughing_of_blood: coughingBlood, weight_loss: weightLoss,
        clubbing_finger_nails: clubbingNails, frequent_cold: frequentCold,
        dry_cough: dryCough, snoring,
      }
      const res = await predictTabular(payload)

      // Collect active symptoms for report
      const symptoms = []
      if (smoking === 2)           symptoms.push('Smoking')
      if (coughing === 2)          symptoms.push('Persistent Coughing')
      if (coughingBlood > 3)       symptoms.push('Coughing of Blood')
      if (shortnessOfBreath === 2) symptoms.push('Shortness of Breath')
      if (chestPain === 2)         symptoms.push('Chest Pain')
      if (wheezing === 2)          symptoms.push('Wheezing')
      if (fatigue === 2)           symptoms.push('Fatigue')
      if (swallowingDiff === 2)    symptoms.push('Swallowing Difficulty')
      if (weightLoss > 3)          symptoms.push('Unexplained Weight Loss')
      if (yellowFingers === 2)     symptoms.push('Yellow Fingers')
      if (dryCough > 3)            symptoms.push('Dry Cough')
      if (frequentCold > 3)        symptoms.push('Frequent Cold')

      navigate('/report', {
        state: {
          source: 'tabular',
          patientInfo: {
            name: name || 'Anonymous',
            age, gender, date_of_birth: dob,
          },
          tabularResult: res.data,
          symptoms,
        },
      })
    } catch (e) {
      setError(e.response?.data?.detail || 'Prediction failed. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-6 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-navy-700 mb-1">Risk Assessment</h1>
        <p className="text-gray-500">Complete the form below to evaluate your lung cancer risk.</p>
      </div>

      <div className="space-y-6">

        {/* Patient Info */}
        <div className="card">
          <p className="section-title">Patient Information</p>
          <div className="grid grid-cols-2 gap-4">
            <div className="col-span-2">
              <label className="label">Full Name</label>
              <input className="input-field" placeholder="e.g. John Smith" value={name} onChange={e => setName(e.target.value)} />
            </div>
            <div>
              <label className="label">Age</label>
              <input className="input-field" type="number" min={1} max={120} value={age} onChange={e => setAge(parseInt(e.target.value) || 0)} />
            </div>
            <div>
              <label className="label">Gender</label>
              <select className="input-field" value={gender} onChange={e => setGender(e.target.value)}>
                <option value="M">Male</option>
                <option value="F">Female</option>
              </select>
            </div>
            <div className="col-span-2">
              <label className="label">Date of Birth</label>
              <input className="input-field" type="date" value={dob} onChange={e => setDob(e.target.value)} />
            </div>
          </div>
        </div>

        {/* Lifestyle */}
        <div className="card">
          <p className="section-title">Lifestyle Factors</p>
          <Toggle label="Smoking"             value={smoking}          onChange={setSmoking} />
          <Toggle label="Alcohol Consumption"  value={alcoholConsuming} onChange={setAlcoholConsuming} />
          <Toggle label="Yellow Fingers"       value={yellowFingers}    onChange={setYellowFingers} hint="Nicotine staining on fingers" />
          <Scale  label="Obesity Level"        min={1} max={7} value={obesity}      onChange={setObesity} />
          <Scale  label="Balanced Diet"        min={1} max={7} value={balancedDiet} onChange={setBalancedDiet} hint="Higher = healthier diet" />
        </div>

        {/* Environmental */}
        <div className="card">
          <p className="section-title">Environmental & Occupational Exposure</p>
          <Scale label="Air Pollution Exposure"      min={1} max={8} value={airPollution}   onChange={setAirPollution} />
          <Scale label="Dust Allergy Exposure"       min={1} max={8} value={dustAllergy}    onChange={setDustAllergy} />
          <Scale label="Occupational Hazard"         min={1} max={8} value={occHazard}      onChange={setOccHazard} />
          <Scale label="Passive Smoker Exposure"     min={1} max={8} value={passiveSmoker}  onChange={setPassiveSmoker} />
        </div>

        {/* Medical History */}
        <div className="card">
          <p className="section-title">Medical History</p>
          <Toggle label="Anxiety"                  value={anxiety}        onChange={setAnxiety} />
          <Toggle label="Peer Pressure"             value={peerPressure}   onChange={setPeerPressure} />
          <Toggle label="Chronic Disease"           value={chronicDisease} onChange={setChronicDisease} />
          <Toggle label="Allergy"                   value={allergy}        onChange={setAllergy} />
          <Scale  label="Genetic Risk"              min={1} max={7} value={geneticRisk}        onChange={setGeneticRisk} />
          <Scale  label="Chronic Lung Disease"      min={1} max={7} value={chronicLungDisease} onChange={setChronicLungDisease} />
        </div>

        {/* Symptoms */}
        <div className="card">
          <p className="section-title">Symptoms</p>
          <Toggle label="Wheezing"              value={wheezing}          onChange={setWheezing} />
          <Toggle label="Coughing"              value={coughing}          onChange={setCoughing} />
          <Toggle label="Fatigue"               value={fatigue}           onChange={setFatigue} />
          <Toggle label="Shortness of Breath"   value={shortnessOfBreath} onChange={setShortnessOfBreath} />
          <Toggle label="Swallowing Difficulty" value={swallowingDiff}    onChange={setSwallowingDiff} />
          <Toggle label="Chest Pain"            value={chestPain}         onChange={setChestPain} />
          <Scale  label="Coughing of Blood"     min={1} max={9} value={coughingBlood}  onChange={setCoughingBlood} />
          <Scale  label="Weight Loss"           min={1} max={9} value={weightLoss}     onChange={setWeightLoss} />
          <Scale  label="Clubbing of Fingernails" min={1} max={9} value={clubbingNails} onChange={setClubbingNails} />
          <Scale  label="Frequent Cold"         min={1} max={7} value={frequentCold}   onChange={setFrequentCold} />
          <Scale  label="Dry Cough"             min={1} max={7} value={dryCough}       onChange={setDryCough} />
          <Scale  label="Snoring"               min={1} max={7} value={snoring}        onChange={setSnoring} />
        </div>

        {error && (
          <div className="flex items-start gap-2 p-4 bg-red-50 border border-red-100 rounded-xl text-red-700 text-sm">
            <AlertCircle size={16} className="mt-0.5 shrink-0" />
            {error}
          </div>
        )}

        <button onClick={handleSubmit} disabled={loading} className="btn-primary w-full justify-center py-4 text-base">
          {loading
            ? <><Loader2 size={18} className="animate-spin" /> Analysing Risk Factors...</>
            : <><ClipboardList size={18} /> Assess My Risk <ChevronRight size={16} /></>}
        </button>
      </div>
    </div>
  )
}
