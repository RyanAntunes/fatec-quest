from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.subject import Subject, Theme


CATALOG = {
    "Português": [
        "Interpretação de textos",
        "Gêneros textuais",
        "Coesão e coerência",
        "Variação linguística",
        "Ortografia e norma culta",
        "Classes de palavras",
        "Formação de palavras",
        "Concordância verbal e nominal",
        "Regência verbal e nominal",
        "Orações, coordenação e subordinação",
        "Denotação e conotação",
        "Intertextualidade",
        "Texto verbal e não verbal",
        "Leitura crítica: fato, opinião e inferência",
    ],
    "Matemática": [
        "Conjuntos numéricos",
        "Operações com números reais",
        "Razão e proporção",
        "Regra de três",
        "Porcentagem, taxas e índices",
        "Notação científica",
        "Sequências, PA e PG",
        "Análise combinatória",
        "Probabilidade",
        "Sistemas lineares",
        "Função afim",
        "Função quadrática",
        "Máximo e mínimo em função quadrática",
        "Função exponencial",
        "Função logarítmica",
        "Leitura de gráficos e tabelas",
    ],
    "Física": [
        "Cinemática",
        "Movimento uniforme e uniformemente variado",
        "Leis de Newton",
        "Forças e equilíbrio",
        "Gravitação universal",
        "Trabalho e energia",
        "Termometria",
        "Calorimetria",
        "Gases e termodinâmica",
        "Óptica geométrica",
        "Ondulatória",
        "Acústica",
        "Eletrostática",
        "Eletrodinâmica",
        "Circuitos elétricos",
        "Eletromagnetismo",
    ],
    "Química": [
        "Matéria e propriedades dos materiais",
        "Misturas e métodos de separação",
        "Transformações químicas",
        "Fórmulas químicas",
        "Balanceamento de equações",
        "Leis ponderais",
        "Estequiometria",
        "Ácidos, bases, sais e óxidos",
        "Química ambiental",
        "Modelos atômicos",
        "Tabela periódica",
        "Ligações químicas",
        "Geometria molecular e polaridade",
        "Soluções e concentração",
        "Química orgânica",
        "Hidrocarbonetos",
        "Polímeros",
    ],
    "Biologia": [
        "Ecologia",
        "Relações ecológicas",
        "Sucessão ecológica",
        "Impactos ambientais",
        "Citologia",
        "Membrana plasmática e transporte celular",
        "Organelas celulares",
        "Mitose e meiose",
        "Reprodução assexuada e sexuada",
        "Fotossíntese e respiração celular",
        "DNA, RNA e síntese proteica",
        "Genética básica",
        "Biotecnologia",
        "Classificação dos seres vivos",
        "Vírus, bactérias e fungos",
        "Fisiologia vegetal e animal",
    ],
    "História": [
        "História Antiga",
        "Idade Média e feudalismo",
        "Renascimento cultural",
        "Formação dos Estados modernos",
        "Expansão marítima",
        "Mercantilismo e colonização",
        "Iluminismo e liberalismo",
        "Revolução Industrial",
        "Revolução Francesa",
        "Imperialismo e neocolonialismo",
        "Primeira Guerra Mundial",
        "Revolução Russa",
        "Nazifascismo",
        "Segunda Guerra Mundial",
        "Guerra Fria",
        "Globalização e neoliberalismo",
        "Brasil Colônia",
        "Brasil Império",
        "Brasil República",
        "Ditadura militar e redemocratização",
    ],
    "Geografia": [
        "Cartografia",
        "Geopolítica",
        "Ordem mundial",
        "Globalização",
        "Industrialização",
        "Urbanização",
        "Espaço rural e agrário",
        "População mundial e brasileira",
        "Migrações",
        "Desigualdades socioespaciais",
        "Relevo e estrutura geológica",
        "Solos",
        "Hidrografia",
        "Clima e mudanças climáticas",
        "Biomas e vegetação",
        "Fontes de energia",
        "Questão ambiental",
    ],
    "Inglês": [
        "Leitura e interpretação em inglês",
        "Skimming e scanning",
        "Vocabulário contextual",
        "Cognatos e falsos cognatos",
        "Pronomes e referências textuais",
        "Conectivos e marcadores discursivos",
        "Verbos modais",
        "Tempos verbais básicos",
        "Gêneros textuais em inglês",
        "Textos, gráficos, tabelas e infográficos",
        "Fato, opinião e inferência",
    ],
    "Raciocínio lógico": [
        "Sequências lógicas",
        "Padrões numéricos",
        "Padrões figurais",
        "Lógica proposicional",
        "Tabelas verdade",
        "Diagramas lógicos",
        "Problemas de contagem",
        "Dedução lógica",
        "Relações e analogias",
        "Interpretação de gráficos e tabelas",
        "Problemas com calendário, idade e tempo",
    ],
    "Situações-problema interdisciplinares": [
        "Leitura de gráficos e tabelas em contexto",
        "Matemática aplicada ao cotidiano",
        "Ciência, tecnologia e sociedade",
        "Meio ambiente e sustentabilidade",
        "Energia e impactos sociais",
        "Saúde pública e sociedade",
        "Urbanização e mobilidade",
        "Consumo, cidadania e economia",
        "Geopolítica e atualidades",
        "Interpretação de textos com dados",
        "Problemas envolvendo múltiplas disciplinas",
    ],
}


def get_or_create_subject(db, name: str) -> Subject:
    subject = db.scalar(select(Subject).where(Subject.name == name))

    if subject:
        return subject

    subject = Subject(name=name)

    if hasattr(subject, "description"):
        subject.description = f"Disciplina/eixo do Vestibular Fatec: {name}"

    db.add(subject)
    db.flush()

    return subject


def get_or_create_theme(db, subject: Subject, name: str) -> Theme:
    theme = db.scalar(
        select(Theme).where(
            Theme.subject_id == subject.id,
            Theme.name == name,
        )
    )

    if theme:
        return theme

    theme = Theme(
        name=name,
        subject_id=subject.id,
    )

    if hasattr(theme, "description"):
        theme.description = f"Tema de {subject.name} alinhado ao programa do Vestibular Fatec."

    db.add(theme)
    db.flush()

    return theme


def seed_catalog() -> None:
    db = SessionLocal()

    try:
        total_subjects = 0
        total_themes = 0

        for subject_name, themes in CATALOG.items():
            subject = get_or_create_subject(db, subject_name)
            total_subjects += 1

            for theme_name in themes:
                get_or_create_theme(db, subject, theme_name)
                total_themes += 1

        db.commit()

        print("Catálogo Fatec cadastrado/atualizado com sucesso.")
        print(f"Disciplinas/eixos processados: {total_subjects}")
        print(f"Temas processados: {total_themes}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_catalog()