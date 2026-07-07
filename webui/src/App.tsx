import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import MainPage from '@/pages/MainPage'
import '@styles/App.css'

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/summary-buddy-chatbot" element={<MainPage />} />
        <Route path="/" element={<MainPage />} />
        <Route path="*" element={<Navigate to="/summary-buddy-chatbot" replace />} />
      </Routes>
    </Router>
  )
}

export default App
