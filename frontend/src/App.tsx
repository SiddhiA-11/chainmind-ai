import { useEffect } from 'react'
import { useStore } from './store'
import { Toaster } from 'react-hot-toast'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ShipmentIntakePage from './pages/ShipmentIntakePage'
import PipelinePage from './pages/PipelinePage'
import DecisionPage from './pages/DecisionPage'
import AnalyticsPage from './pages/AnalyticsPage'
import NavBar from './components/layout/NavBar'

export default function App() {
  const { theme, currentPage, isLoggedIn } = useStore()
  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
  }, [theme])
  const isAuth = currentPage === 'login' || currentPage === 'register'
  return (
    <div className="scanlines" style={{ minHeight: '100vh', background: 'var(--bg-primary)' }}>
      <Toaster position="top-right" toastOptions={{ style: { background: 'var(--surface)', color: 'var(--text-primary)', border: '1px solid var(--border)', fontSize: '13px' }, duration: 3000 }} />
      {!isAuth && isLoggedIn && <NavBar />}
      <main style={{ paddingTop: !isAuth && isLoggedIn ? '52px' : '0' }}>
        {currentPage === 'login'     && <LoginPage />}
        {currentPage === 'register'  && <RegisterPage />}
        {currentPage === 'upload'    && <ShipmentIntakePage />}
        {currentPage === 'pipeline'  && <PipelinePage />}
        {currentPage === 'decision'  && <DecisionPage />}
        {currentPage === 'analytics' && <AnalyticsPage />}
      </main>
    </div>
  )
}
