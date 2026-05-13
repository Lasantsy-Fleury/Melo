import Layout from '../components/Layout/Layout'
import { Link } from 'react-router-dom'

const LandingPage = () => {
  return (
    <Layout>
      <div className="landing-shell">
        <header className="landing-header">
          <p className="landing-overline">Studio Musical Pro</p>
          <h1 className="landing-title">
            Une suite musicale complete pour convertir, produire et partager.
          </h1>
          <p className="landing-subtitle">
            Centralisez vos conversions solfa, partitions et MIDI dans une interface
            claire, rapide et professionnelle.
          </p>
          <div className="landing-actions">
            <Link to="/login" className="app-button app-button-primary">
              Se connecter
            </Link>
            <a href="#features" className="app-button">
              Voir les fonctionnalites
            </a>
          </div>
        </header>

        <section id="features" className="landing-grid">
          <div className="landing-card">
            <p className="landing-card-title">Pipeline intelligent</p>
            <p className="landing-card-text">
              Transformez vos partitions en audio et MIDI en quelques secondes.
            </p>
          </div>
          <div className="landing-card">
            <p className="landing-card-title">Studio MIDI avance</p>
            <p className="landing-card-text">
              Composez avec silences, accords et export audio instantane.
            </p>
          </div>
          <div className="landing-card">
            <p className="landing-card-title">Bibliotheque unifiee</p>
            <p className="landing-card-text">
              Retrouvez toutes vos sorties (MP3, MIDI, PDF) dans un dashboard unique.
            </p>
          </div>
        </section>
      </div>
    </Layout>
  )
}

export default LandingPage
