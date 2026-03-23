import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Home from './pages/Home'
import ImageDetection from './pages/ImageDetection'
import RiskAssessment from './pages/RiskAssessment'
import ReportPage from './pages/ReportPage'

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="pt-16">
        <Routes>
          <Route path="/"               element={<Home />} />
          <Route path="/image-detection" element={<ImageDetection />} />
          <Route path="/risk-assessment" element={<RiskAssessment />} />
          <Route path="/report"          element={<ReportPage />} />
        </Routes>
      </main>
    </div>
  )
}
