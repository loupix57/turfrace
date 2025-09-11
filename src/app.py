# Interface Streamlit pour TurfRace

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from data_collectors.race_collector import RaceDataCollector
from data_processors.data_processor import DataProcessor
from models.prediction_model import PredictionModel
from models.statistics_analyzer import StatisticsAnalyzer

# Configuration de la page
st.set_page_config(
    page_title="TurfRace - Analyse des Courses Hippiques",
    page_icon="🏇",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Titre principal
st.markdown('<h1 class="main-header">🏇 TurfRace</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Analyse et Prédiction des Courses Hippiques</p>', unsafe_allow_html=True)

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.selectbox(
    "Choisir une page",
    ["Accueil", "Collecte de Données", "Analyse Statistique", "Prédictions", "Visualisations"]
)

# Initialisation des instances
@st.cache_resource
def get_instances():
    return {
        'collector': RaceDataCollector(),
        'processor': DataProcessor(),
        'model': PredictionModel("random_forest"),
        'analyzer': StatisticsAnalyzer()
    }

instances = get_instances()

# Page d'accueil
if page == "Accueil":
    st.header("Bienvenue sur TurfRace")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>📊 Collecte de Données</h3>
            <p>Récupération automatique des données de courses depuis diverses sources</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>🤖 Prédictions ML</h3>
            <p>Modèles de machine learning pour prédire les résultats des courses</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>📈 Analyse Statistique</h3>
            <p>Statistiques détaillées et analyse des tendances</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Statistiques rapides
    st.subheader("Statistiques Rapides")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Modèles Disponibles", "3", "RandomForest, XGBoost, GradientBoosting")
    
    with col2:
        st.metric("Sources de Données", "5+", "PMU, Genybet, Equidia...")
    
    with col3:
        st.metric("Features Analysées", "20+", "Cotes, Jockeys, Entraîneurs...")
    
    with col4:
        st.metric("Précision Moyenne", "65%", "Sur les données de test")

# Page de collecte de données
elif page == "Collecte de Données":
    st.header("📊 Collecte de Données")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Paramètres de Collecte")
        
        date_input = st.date_input(
            "Date de la course",
            value=datetime.now().date(),
            help="Sélectionnez la date pour laquelle vous voulez récupérer les données"
        )
        
        track_input = st.text_input(
            "Hippodrome (optionnel)",
            placeholder="Ex: ParisLongchamp, Chantilly...",
            help="Laissez vide pour récupérer toutes les courses"
        )
        
        if st.button("🔄 Collecter les Données", type="primary"):
            with st.spinner("Collecte en cours..."):
                try:
                    race_data = instances['collector'].collect_race_data(
                        date_input.strftime("%Y-%m-%d"),
                        track_input if track_input else None
                    )
                    
                    if not race_data.empty:
                        st.success(f"✅ {len(race_data)} courses collectées avec succès!")
                        
                        # Afficher les données
                        st.subheader("Données Collectées")
                        st.dataframe(race_data, use_container_width=True)
                        
                        # Sauvegarder en session
                        st.session_state['race_data'] = race_data
                    else:
                        st.warning("⚠️ Aucune donnée trouvée pour cette date")
                
                except Exception as e:
                    st.error(f"❌ Erreur lors de la collecte: {str(e)}")
    
    with col2:
        st.subheader("Actions")
        
        if st.button("🧹 Nettoyer les Données"):
            if 'race_data' in st.session_state:
                with st.spinner("Nettoyage en cours..."):
                    try:
                        cleaned_data = instances['processor'].clean_race_data(st.session_state['race_data'])
                        st.session_state['cleaned_data'] = cleaned_data
                        st.success("✅ Données nettoyées!")
                    except Exception as e:
                        st.error(f"❌ Erreur: {str(e)}")
            else:
                st.warning("⚠️ Aucune donnée à nettoyer")
        
        if st.button("📊 Créer des Features"):
            if 'cleaned_data' in st.session_state:
                with st.spinner("Création des features..."):
                    try:
                        features_data = instances['processor'].create_features(st.session_state['cleaned_data'])
                        st.session_state['features_data'] = features_data
                        st.success("✅ Features créées!")
                    except Exception as e:
                        st.error(f"❌ Erreur: {str(e)}")
            else:
                st.warning("⚠️ Aucune donnée nettoyée disponible")

# Page d'analyse statistique
elif page == "Analyse Statistique":
    st.header("📈 Analyse Statistique")
    
    if 'features_data' in st.session_state:
        # Charger les données dans l'analyseur
        instances['analyzer'].load_data(st.session_state['features_data'])
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("Types d'Analyse")
            analysis_type = st.selectbox(
                "Choisir le type d'analyse",
                ["Statistiques de Base", "Performance des Jockeys", "Performance des Entraîneurs", 
                 "Précision des Cotes", "Biais des Hippodromes", "Impact de la Distance"]
            )
        
        with col2:
            st.subheader("Résultats")
            
            if st.button("🔍 Analyser", type="primary"):
                with st.spinner("Analyse en cours..."):
                    try:
                        if analysis_type == "Statistiques de Base":
                            results = instances['analyzer'].calculate_basic_stats()
                        elif analysis_type == "Performance des Jockeys":
                            results = instances['analyzer'].analyze_jockey_performance()
                        elif analysis_type == "Performance des Entraîneurs":
                            results = instances['analyzer'].analyze_trainer_performance()
                        elif analysis_type == "Précision des Cotes":
                            results = instances['analyzer'].analyze_odds_accuracy()
                        elif analysis_type == "Biais des Hippodromes":
                            results = instances['analyzer'].analyze_track_bias()
                        elif analysis_type == "Impact de la Distance":
                            results = instances['analyzer'].analyze_distance_impact()
                        
                        st.json(results)
                        
                    except Exception as e:
                        st.error(f"❌ Erreur lors de l'analyse: {str(e)}")
    else:
        st.warning("⚠️ Veuillez d'abord collecter et traiter des données")

# Page de prédictions
elif page == "Prédictions":
    st.header("🤖 Prédictions")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Configuration du Modèle")
        
        model_type = st.selectbox(
            "Type de modèle",
            ["random_forest", "xgboost", "gradient_boosting"],
            help="RandomForest est recommandé pour la stabilité"
        )
        
        if st.button("🎯 Entraîner le Modèle", type="primary"):
            if 'features_data' in st.session_state:
                with st.spinner("Entraînement en cours..."):
                    try:
                        # Préparer les données pour le ML
                        X, y = instances['processor'].prepare_for_ml(
                            st.session_state['features_data'], 
                            'position'
                        )
                        
                        if not X.empty and not y.empty:
                            # Changer le type de modèle
                            instances['model'].model_type = model_type
                            instances['model'].is_trained = False
                            
                            # Entraîner
                            metrics = instances['model'].train(X, y)
                            
                            st.success("✅ Modèle entraîné avec succès!")
                            st.metric("Précision", f"{metrics['accuracy']:.3f}")
                            
                            # Sauvegarder le modèle entraîné
                            st.session_state['trained_model'] = instances['model']
                        else:
                            st.error("❌ Données insuffisantes pour l'entraînement")
                    
                    except Exception as e:
                        st.error(f"❌ Erreur lors de l'entraînement: {str(e)}")
            else:
                st.warning("⚠️ Veuillez d'abord traiter des données")
    
    with col2:
        st.subheader("Prédictions")
        
        if st.button("🔮 Générer des Prédictions"):
            if 'trained_model' in st.session_state and st.session_state['trained_model'].is_trained:
                with st.spinner("Génération des prédictions..."):
                    try:
                        # Utiliser les données actuelles pour les prédictions
                        if 'features_data' in st.session_state:
                            X, _ = instances['processor'].prepare_for_ml(
                                st.session_state['features_data'], 
                                'position'
                            )
                            
                            if not X.empty:
                                predictions = st.session_state['trained_model'].predict(X)
                                probabilities = st.session_state['trained_model'].predict_proba(X)
                                
                                # Créer un DataFrame avec les résultats
                                results_df = pd.DataFrame({
                                    'Cheval': [f'Cheval {i+1}' for i in range(len(predictions))],
                                    'Position Prédite': predictions,
                                    'Confiance': [max(prob) for prob in probabilities]
                                })
                                
                                st.dataframe(results_df, use_container_width=True)
                                
                                # Graphique des prédictions
                                fig = px.bar(
                                    results_df, 
                                    x='Cheval', 
                                    y='Confiance',
                                    title='Confiance des Prédictions par Cheval',
                                    color='Confiance',
                                    color_continuous_scale='viridis'
                                )
                                st.plotly_chart(fig, use_container_width=True)
                            else:
                                st.error("❌ Données insuffisantes pour les prédictions")
                    except Exception as e:
                        st.error(f"❌ Erreur lors des prédictions: {str(e)}")
            else:
                st.warning("⚠️ Veuillez d'abord entraîner un modèle")

# Page de visualisations
elif page == "Visualisations":
    st.header("📊 Visualisations")
    
    if 'features_data' in st.session_state:
        data = st.session_state['features_data']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Distribution des Cotes")
            if 'odds' in data.columns:
                fig = px.histogram(data, x='odds', nbins=20, title='Distribution des Cotes')
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Positions par Cote")
            if 'odds' in data.columns and 'position' in data.columns:
                fig = px.scatter(data, x='odds', y='position', title='Position vs Cote')
                st.plotly_chart(fig, use_container_width=True)
        
        # Graphique des performances par jockey
        if 'jockey' in data.columns and 'position' in data.columns:
            st.subheader("Performance des Jockeys")
            jockey_performance = data.groupby('jockey')['position'].agg(['count', 'mean']).reset_index()
            jockey_performance = jockey_performance[jockey_performance['count'] >= 2]  # Au moins 2 courses
            
            fig = px.scatter(
                jockey_performance, 
                x='count', 
                y='mean', 
                size='count',
                hover_name='jockey',
                title='Performance des Jockeys (Taille = Nombre de courses)'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.warning("⚠️ Veuillez d'abord collecter et traiter des données")

# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #666;">TurfRace v1.0 - Application d\'analyse des courses hippiques</p>',
    unsafe_allow_html=True
)