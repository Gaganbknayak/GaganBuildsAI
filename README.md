<div align="center">

# Gagan Builds AI

### AI Developer · Machine Learning · Deep Learning · Neural Networks

An interactive portfolio of practical AI/ML projects, built to make model behavior easier to explore.

📍 Bengaluru, India

[🌐 View the live portfolio](https://gaganbknayak.github.io/GaganBuildsAI/)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)

</div>

---

## Featured work

### GenAIStudio

[![GenAIStudio dashboard](https://raw.githubusercontent.com/Gaganbknayak/GenAIStudio/main/docs/images/dashboard.png)](https://github.com/Gaganbknayak/GenAIStudio)

Interactive educational dashboard and lab comparing generative and discriminative models, with out-of-distribution probes, synthetic 2D data, autoregressive text sampling, digit synthesis, and feature-correlation demonstrations.

[Explore GenAIStudio →](https://github.com/Gaganbknayak/GenAIStudio)

| NeuroLab AI | Supervised Learning Studio |
|---|---|
| [![NeuroLab dashboard](https://raw.githubusercontent.com/Gaganbknayak/NeuroLab_AI_Project/master/docs/images/neuron-dashboard.png)](https://github.com/Gaganbknayak/NeuroLab_AI_Project) | [![Supervised Learning dashboard](https://raw.githubusercontent.com/Gaganbknayak/SupervisedLearning_Studio_Lab/main/assets/dashboard-preview.png)](https://github.com/Gaganbknayak/SupervisedLearning_Studio_Lab) |
| Interactive neuron, forward-pass, softmax, and nonlinear MLP playground. | Regression, classification, diagnostics, and interpretability lab. |
| [Explore NeuroLab →](https://github.com/Gaganbknayak/NeuroLab_AI_Project) | [Explore the studio →](https://github.com/Gaganbknayak/SupervisedLearning_Studio_Lab) |

| VisionSeq AI |
|---|
| [![VisionSeq AI CNN and forecasting dashboards](https://raw.githubusercontent.com/Gaganbknayak/VisionSeq-AI/main/images/visionseq-dashboard.png)](https://github.com/Gaganbknayak/VisionSeq-AI) |
| Interactive CNN chest-radiograph classification and RNN, LSTM, and GRU forecasting dashboard. |
| [Explore VisionSeq AI →](https://github.com/Gaganbknayak/VisionSeq-AI) |

### More projects

- [Unsupervised Learning Studio](https://github.com/Gaganbknayak/UnsupervisedLearning_Studio_Lab) — K-Means clustering, PCA, and cluster diagnostics.
- [End-to-End Data Pipeline](https://github.com/Gaganbknayak/End-to-End-Data-Pipeline) — Notebook workflow for dimensions, full/incremental fact loads, and SQL enrichment.
- [Car Price Prediction](https://github.com/Gaganbknayak/car_price_prediction_Using_ML) — Streamlit price-estimation demo using a bundled model.

## Latest project updates

- **GenAIStudio:** showcases an interactive educational lab for comparing generative and discriminative models, with out-of-distribution probes, synthetic 2D data, autoregressive text sampling, digit synthesis, and feature-correlation demonstrations.
- **VisionSeq AI:** added dashboard screenshots for the CNN radiograph interface and RNN, LSTM, and GRU forecasting interface.
- **Data Pipeline:** added a notebook guide and documented the processing stages.
- **Car Price Prediction:** added local setup steps and model compatibility notes.

## Run the portfolio locally

```bash
python -m http.server 8000
```

Open `http://localhost:8000`. The responsive portfolio loads its curated project cards from `projects.json` using `portfolio.js`.

To refresh project descriptions, topics, default branches, and verified dashboard preview images from the public GitHub repositories:

```bash
python scripts/sync_projects.py
```

Set `GITHUB_TOKEN` or `GH_TOKEN` to raise the GitHub API rate limit. The scheduled GitHub Actions workflow also refreshes this data daily; run it manually with the **Sync portfolio projects** workflow when needed.

## Live portfolio

Visit **[Gagan Builds AI](https://gaganbknayak.github.io/GaganBuildsAI/)**. The site is published with GitHub Pages from `index.html` on the `main` branch.

## Site details

- `index.html` contains the responsive portfolio, social-sharing metadata, and keyboard-accessible navigation.
- `portfolio.js` safely renders the project list from `projects.json`.
- `projects.json` stores the curated portfolio entries and synced GitHub repository metadata.
- `scripts/sync_projects.py` refreshes repository details and chooses dashboard images only when they exist in a repository.
- `favicon.svg` provides the matching browser-tab icon.
- `404.html` gives visitors a branded route back when a page is missing.
- Push updates to `main` to publish changes through GitHub Pages.
