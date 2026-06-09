import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import './LandingPage.css'
import fatecHero from '../img/FATEC-Itapetininga-Fachada-2-scaled-1.jpg'

import imgSimulado from '../img/realizando_simulado.png'
import imgEstudantes from '../img/estudantes.png'
import imgOrientacao from '../img/orientacao.png'

export default function LandingPage() {
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <div className="landing-page">
      <div className="topbar">
        <div className="topbar-inner">
          <span>Plataforma de apoio à preparação para o Vestibular Fatec</span>
        </div>
      </div>

      <header className="navbar">
        <div className="navbar-inner">
          <div className="navbar__brand">
            <div className="navbar__logo-mark">FATEC</div>
            <div className="navbar__brand-text">
              <span>Simulador</span>
              <span>Vestibular Fatec</span>
            </div>
          </div>

          <nav className={`navbar__links ${menuOpen ? 'navbar__links--open' : ''}`}>
            <a href="#inicio">Início</a>
            <a href="#simulador">Simulador</a>
            <a href="#sobre">Sobre</a>
            <a href="#contato">Contato</a>
          </nav>

          <button className="navbar__cta" onClick={() => navigate('/login')}>
            Acessar simulador
          </button>

          <button className="navbar__toggle" onClick={() => setMenuOpen((prev) => !prev)}>
            ☰
          </button>
        </div>
      </header>

      <main>
        <section
          className="hero"
          id="inicio"
          style={{ '--hero-image': `url(${fatecHero})` }}
        >
          <div className="hero-overlay">
            <p className="hero-tag">Vestibular Fatec</p>

            <h1 className="hero-title">
              Prepare-se para o Vestibular Fatec com apoio de inteligência artificial
            </h1>

            <p className="hero-subtitle">
              Plataforma digital para geração de questões, prática orientada,
              simulados e acompanhamento de desempenho dos estudantes.
            </p>

            <div className="hero-actions">
              <button className="btn-primary" onClick={() => navigate('/register')}>
                Criar conta
              </button>

              <button className="btn-outline" onClick={() => navigate('/login')}>
                Acessar sistema
              </button>
            </div>
          </div>
        </section>

        <section className="section" id="simulador">
          <div className="section-header">
            <h2 className="section-title">Destaques do simulador</h2>

            <p className="section-subtitle">
              Uma plataforma pensada para apoiar estudantes na preparação para o
              Vestibular Fatec, com recursos de prática, feedback e acompanhamento.
            </p>
          </div>

          <div className="highlights">
            <div className="highlight-item">
              <h3>IA</h3>
              <span>Questões geradas automaticamente</span>
              <p>
                Geração de questões com enunciado, alternativas, gabarito e explicação,
                de acordo com a disciplina, o tema e a dificuldade selecionados.
              </p>
            </div>

            <div className="highlight-item">
              <h3>FOCO</h3>
              <span>Preparação direcionada</span>
              <p>
                Conteúdos organizados por áreas avaliadas no vestibular, permitindo
                que o estudante pratique de forma mais objetiva e estratégica.
              </p>
            </div>

            <div className="highlight-item">
              <h3>EVOLUÇÃO</h3>
              <span>Acompanhamento do desempenho</span>
              <p>
                Registro de tentativas, acertos, dificuldades e histórico de estudo
                para apoiar uma preparação contínua e personalizada.
              </p>
            </div>
          </div>

          <div className="cards-grid">
            <article className="card">
              <div className="card-media">
                <img src={imgSimulado} alt="Alunos realizando simulado" />
              </div>

              <div className="card-body">
                <p className="card-tag">Geração de questões</p>

                <h3 className="card-title">
                  Crie listas de exercícios em poucos cliques
                </h3>

                <p className="card-text">
                  Escolha disciplina, tema e nível de dificuldade para gerar questões
                  completas e alinhadas ao perfil do vestibular.
                </p>
              </div>

              <div className="card-footer">
                <button className="card-button" onClick={() => navigate('/register')}>
                  Começar
                </button>
              </div>
            </article>

            <article className="card">
              <div className="card-media">
                <img src={imgEstudantes} alt="Estudantes estudando em grupo" />
              </div>

              <div className="card-body">
                <p className="card-tag">Prática orientada</p>

                <h3 className="card-title">
                  Estude com feedback imediato
                </h3>

                <p className="card-text">
                  Após responder, o estudante recebe correção, explicação da alternativa
                  correta e orientação para revisar o conteúdo.
                </p>
              </div>

              <div className="card-footer">
                <button className="card-button" onClick={() => navigate('/login')}>
                  Acessar
                </button>
              </div>
            </article>

            <article className="card">
              <div className="card-media">
                <img src={imgOrientacao} alt="Professor orientando estudantes" />
              </div>

              <div className="card-body">
                <p className="card-tag">Acompanhamento</p>

                <h3 className="card-title">
                  Visualize sua evolução nos estudos
                </h3>

                <p className="card-text">
                  Acompanhe tentativas, taxa de acerto, disciplinas praticadas e
                  relatórios de desempenho ao longo da preparação.
                </p>
              </div>

              <div className="card-footer">
                <button className="card-button" onClick={() => navigate('/login')}>
                  Ver painel
                </button>
              </div>
            </article>
          </div>
        </section>

        <section className="section" id="sobre">
          <div className="two-column-text">
            <h3>Aprendizado apoiado por tecnologia</h3>

            <div>
              <p>
                O simulador utiliza inteligência artificial para apoiar a criação de
                questões e atividades de estudo, tornando a preparação mais dinâmica,
                acessível e personalizada.
              </p>

              <p>
                A plataforma permite que o estudante pratique diferentes temas,
                revise conteúdos e acompanhe sua evolução de forma contínua.
              </p>
            </div>

            <div>
              <p>
                Com recursos de geração automática, correção e relatórios, o sistema
                contribui para uma rotina de estudos mais organizada e eficiente.
              </p>

              <p>
                A proposta é oferecer uma experiência digital moderna para fortalecer
                a preparação dos candidatos ao Vestibular Fatec.
              </p>
            </div>
          </div>
        </section>
      </main>

      <footer className="footer" id="contato">
        <div className="footer-inner">
          <div className="footer-info">
            <strong>Simulador Vestibular Fatec</strong>

            <span>
              Plataforma digital de apoio aos estudos e à preparação para o ingresso
              no ensino superior tecnológico.
            </span>

            <div className="footer-small">
              Recurso educacional com geração de questões, feedback automático e
              acompanhamento de desempenho dos estudantes.
            </div>
          </div>

          <button
            className="footer-back-top"
            onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          >
            Voltar ao topo ▲
          </button>
        </div>
      </footer>
    </div>
  )
}