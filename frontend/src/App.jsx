import { useState, useEffect } from 'react'
import RevenueChart from './components/RevenueChart'
import TopCustomersTable from './components/TopCustomersTable'
import CategoryChart from './components/CategoryChart'
import RegionalTable from './components/RegionalTable'

const API_BASE = 'http://localhost:8000'

function useFetch(endpoint) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchData = () => {
    setLoading(true)
    setError(null)
    fetch(`${API_BASE}${endpoint}`)
      .then(res => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then(json => {
        setData(json)
        setLoading(false)
      })
      .catch(err => {
        setError(err.message)
        setLoading(false)
      })
  }

  useEffect(() => { fetchData() }, [endpoint])

  return { data, loading, error, retry: fetchData }
}

function Loading() {
  return (
    <div className="loading-container">
      <div className="spinner"></div>
      <span className="loading-text">Loading data…</span>
    </div>
  )
}

function ErrorState({ message, onRetry }) {
  return (
    <div className="error-container">
      <span className="error-icon">⚠</span>
      <span className="error-text">{message}</span>
      <button className="retry-btn" onClick={onRetry}>Retry</button>
    </div>
  )
}

function App() {
  const revenue = useFetch('/api/revenue')
  const customers = useFetch('/api/top-customers')
  const categories = useFetch('/api/categories')
  const regions = useFetch('/api/regions')

  return (
    <div className="app">
      <header className="app-header">
        <h1>DataMine Analytics</h1>
        <p>Real-time data pipeline dashboard</p>
      </header>

      <div className="dashboard-grid">
        {/* Revenue Chart — full width */}
        <div className="card full-width accent-indigo">
          <div className="card-title"><span className="icon">📈</span> Monthly Revenue</div>
          {revenue.loading ? <Loading /> :
            revenue.error ? <ErrorState message={revenue.error} onRetry={revenue.retry} /> :
              <RevenueChart data={revenue.data} />}
        </div>

        {/* Category Chart */}
        <div className="card accent-cyan">
          <div className="card-title"><span className="icon">📊</span> Category Performance</div>
          {categories.loading ? <Loading /> :
            categories.error ? <ErrorState message={categories.error} onRetry={categories.retry} /> :
              <CategoryChart data={categories.data} />}
        </div>

        {/* Top Customers Table */}
        <div className="card accent-warm">
          <div className="card-title"><span className="icon">🏆</span> Top Customers</div>
          {customers.loading ? <Loading /> :
            customers.error ? <ErrorState message={customers.error} onRetry={customers.retry} /> :
              <TopCustomersTable data={customers.data} />}
        </div>

        {/* Regional Summary — full width */}
        <div className="card full-width accent-emerald">
          <div className="card-title"><span className="icon">🌍</span> Regional Summary</div>
          {regions.loading ? <Loading /> :
            regions.error ? <ErrorState message={regions.error} onRetry={regions.retry} /> :
              <RegionalTable data={regions.data} />}
        </div>
      </div>
    </div>
  )
}

export default App
