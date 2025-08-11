import streamlit as st
import pandas as pd
import os
import plotly.express as px

st.set_page_config(page_title="Gestion Équipe Foot", page_icon="⚽", layout="wide")

# Fichiers
FICHIER_JOUEURS = "joueurs.csv"
FICHIER_MATCHS = "matchs.csv"
FICHIER_FEUILLES = "feuilles_match.csv"

# Chargement des données
joueurs = pd.read_csv(FICHIER_JOUEURS) if os.path.exists(FICHIER_JOUEURS) else pd.DataFrame(columns=["Nom", "Numéro", "Poste", "Buts", "Passes"])
matchs = pd.read_csv(FICHIER_MATCHS) if os.path.exists(FICHIER_MATCHS) else pd.DataFrame(columns=["Date", "Adversaire", "Lieu", "Buts marqués", "Buts encaissés"])
feuilles = pd.read_csv(FICHIER_FEUILLES) if os.path.exists(FICHIER_FEUILLES) else pd.DataFrame(columns=["Match ID", "Joueur", "Buts", "Passes", "Jaunes", "Rouges"])

# Menu
menu = st.sidebar.radio("📋 Menu", ["🏠 Tableau de bord", "👥 Joueurs", "📅 Matchs", "📑 Feuille de match", "📊 Statistiques"])

# --- Tableau de bord ---
if menu == "🏠 Tableau de bord":
    st.title("⚽ Tableau de bord")
    col1, col2 = st.columns(2)

    with col1:
        if not matchs.empty:
            prochains = matchs[matchs["Buts marqués"].isna()]
            if not prochains.empty:
                prochain_match = prochains.iloc[0]
                st.subheader("📅 Prochain match")
                st.write(f"**{prochain_match['Date']}** vs **{prochain_match['Adversaire']}** à {prochain_match['Lieu']}")
            else:
                st.info("Aucun match à venir")
        else:
            st.warning("Aucun match enregistré")

    with col2:
        if not matchs.empty:
            st.subheader("📈 Progression des points")
            df_scores = matchs.dropna(subset=["Buts marqués", "Buts encaissés"]).copy()
            df_scores["Points cumulés"] = (
                (df_scores["Buts marqués"] > df_scores["Buts encaissés"]) * 3 +
                (df_scores["Buts marqués"] == df_scores["Buts encaissés"]) * 1
            ).cumsum()
            fig = px.line(df_scores, x="Date", y="Points cumulés", markers=True)
            st.plotly_chart(fig, use_container_width=True)

# --- Joueurs ---
elif menu == "👥 Joueurs":
    st.title("👥 Gestion des joueurs")
    st.dataframe(joueurs)

    nom = st.text_input("Nom du joueur")
    numero = st.number_input("Numéro", min_value=1)
    poste = st.selectbox("Poste", ["Gardien", "Défenseur", "Milieu", "Attaquant"])

    if st.button("Ajouter joueur"):
        if nom.strip() != "":
            joueurs.loc[len(joueurs)] = [nom, numero, poste, 0, 0]
            joueurs.to_csv(FICHIER_JOUEURS, index=False)
            st.success(f"✅ Joueur {nom} ajouté et sauvegardé")
        else:
            st.error("❌ Veuillez entrer un nom")

# --- Matchs ---
elif menu == "📅 Matchs":
    st.title("📅 Gestion des matchs")
    st.dataframe(matchs)

    st.subheader("➕ Ajouter un match")
    date = st.date_input("Date du match")
    adversaire = st.text_input("Adversaire")
    lieu = st.text_input("Lieu")

    if st.button("Ajouter match"):
        if adversaire.strip() != "":
            matchs.loc[len(matchs)] = [date, adversaire, lieu, None, None]
            matchs.to_csv(FICHIER_MATCHS, index=False)
            st.success("✅ Match ajouté et sauvegardé")
        else:
            st.error("❌ Veuillez entrer le nom de l’adversaire")

    st.subheader("✏️ Mettre à jour un score")
    if not matchs.empty:
        match_selection = st.selectbox("Choisir un match", matchs.index, format_func=lambda i: f"{matchs.loc[i, 'Date']} vs {matchs.loc[i, 'Adversaire']}")
        buts_marques = st.number_input("Buts marqués", min_value=0)
        buts_encaisses = st.number_input("Buts encaissés", min_value=0)
        if st.button("Enregistrer le score"):
            matchs.at[match_selection, "Buts marqués"] = buts_marques
            matchs.at[match_selection, "Buts encaissés"] = buts_encaisses
            matchs.to_csv(FICHIER_MATCHS, index=False)
            st.success("✅ Score mis à jour")

# --- Feuille de match ---
elif menu == "📑 Feuille de match":
    st.title("📑 Feuille de match détaillée")

    if not matchs.empty and not joueurs.empty:
        match_selection = st.selectbox("Sélectionner un match", matchs.index, format_func=lambda i: f"{matchs.loc[i, 'Date']} vs {matchs.loc[i, 'Adversaire']}")

        for _, joueur in joueurs.iterrows():
            st.subheader(f"{joueur['Nom']} (#{joueur['Numéro']})")
            buts = st.number_input(f"Buts de {joueur['Nom']}", min_value=0, key=f"buts_{joueur['Nom']}")
            passes = st.number_input(f"Passes de {joueur['Nom']}", min_value=0, key=f"passes_{joueur['Nom']}")
            jaunes = st.number_input(f"Cartons jaunes de {joueur['Nom']}", min_value=0, max_value=2, key=f"jaunes_{joueur['Nom']}")
            rouges = st.number_input(f"Cartons rouges de {joueur['Nom']}", min_value=0, max_value=1, key=f"rouges_{joueur['Nom']}")

            if st.button(f"Enregistrer {joueur['Nom']}"):
                nouvelles_stats = pd.DataFrame([[match_selection, joueur["Nom"], buts, passes, jaunes, rouges]],
                                               columns=["Match ID", "Joueur", "Buts", "Passes", "Jaunes", "Rouges"])
                feuilles = pd.concat([feuilles, nouvelles_stats], ignore_index=True)
                feuilles.to_csv(FICHIER_FEUILLES, index=False)
                joueurs.loc[joueurs["Nom"] == joueur["Nom"], "Buts"] += buts
                joueurs.loc[joueurs["Nom"] == joueur["Nom"], "Passes"] += passes
                joueurs.to_csv(FICHIER_JOUEURS, index=False)
                st.success(f"✅ Stats enregistrées pour {joueur['Nom']}")

    else:
        st.warning("⚠️ Ajoute d'abord des joueurs et des matchs.")

# --- Statistiques ---
elif menu == "📊 Statistiques":
    st.title("📊 Statistiques")
    if not matchs.empty:
        victoires = sum(matchs["Buts marqués"] > matchs["Buts encaissés"])
        defaites = sum(matchs["Buts marqués"] < matchs["Buts encaissés"])
        nuls = sum(matchs["Buts marqués"] == matchs["Buts encaissés"])
        points = victoires * 3 + nuls * 1

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🏆 Points", points)
        col2.metric("✅ Victoires", victoires)
        col3.metric("➖ Nuls", nuls)
        col4.metric("❌ Défaites", defaites)

        if not joueurs.empty:
            st.subheader("🥇 Top buteurs")
            st.table(joueurs.sort_values("Buts", ascending=False)[["Nom", "Buts"]].head(5))

        st.subheader("⚽ Buts marqués vs encaissés")
        df_buts = pd.DataFrame({
            "Type": ["Buts marqués", "Buts encaissés"],
            "Valeur": [matchs["Buts marqués"].dropna().sum(), matchs["Buts encaissés"].dropna().sum()]
        })
        fig_buts = px.bar(df_buts, x="Type", y="Valeur", color="Type", text="Valeur")
        st.plotly_chart(fig_buts, use_container_width=True)
    else:
        st.warning("Pas encore de données")

