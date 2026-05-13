interface DashboardMetric {
  label: string
  value: string
  detail?: string
}

interface DashboardOverviewProps {
  title: string
  subtitle: string
  metrics: DashboardMetric[]
}

const DashboardOverview = ({ title, subtitle, metrics }: DashboardOverviewProps) => {
  return (
    <section className="app-overview">
      <div className="app-overview-header">
        <div>
          <p className="app-overline">Tableau de bord</p>
          <h1 className="app-title">{title}</h1>
          <p className="app-subtitle">{subtitle}</p>
        </div>
        <div className="app-overview-actions">
          <button type="button" className="app-button app-button-primary">
            Nouveau projet
          </button>
          <button type="button" className="app-button">
            Voir les templates
          </button>
        </div>
      </div>

      <div className="app-metrics">
        {metrics.map((metric) => (
          <div key={metric.label} className="app-metric-card">
            <p className="app-metric-label">{metric.label}</p>
            <p className="app-metric-value">{metric.value}</p>
            {metric.detail && <p className="app-metric-detail">{metric.detail}</p>}
          </div>
        ))}
      </div>
    </section>
  )
}

export default DashboardOverview
