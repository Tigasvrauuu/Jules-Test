# Deployment Instructions for Scientific Article Search Engine

This document provides instructions for deploying the Streamlit application.

## Prerequisites

1.  **Project Files:** Ensure all project files are up-to-date:
    *   `streamlit_app.py`
    *   `app/search_client.py`
    *   `app/ai_features.py`
    *   `app/__init__.py`
    *   `requirements.txt` (This should be in the root of your project directory)
    *   Optionally, a `.python-version` file specifying `3.12.11` (or your Python version) or a `runtime.txt` for Heroku/Python version specification.

2.  **Git Repository:** The project should be in a Git repository.

3.  **GitHub Account:** For Streamlit Community Cloud or Hugging Face Spaces (if using GitHub integration).

4.  **Hugging Face Account (Optional):** If deploying to Hugging Face Spaces.

## Option 1: Deploying to Streamlit Community Cloud

Streamlit Community Cloud is often the simplest way to deploy public Streamlit apps.

1.  **Push to Public GitHub Repository:**
    *   Ensure your project, including `requirements.txt` and `streamlit_app.py` at the root of the repo (or specify the path to `streamlit_app.py` in Streamlit Cloud settings), is pushed to a public GitHub repository.
    *   The structure should ideally be:
        ```
        your-repo-name/
        ├── streamlit_app.py
        ├── requirements.txt
        ├── .python-version  (optional, e.g., content: 3.12.11)
        └── app/
            ├── __init__.py
            ├── search_client.py
            └── ai_features.py
        ```

2.  **Sign Up/Log In to Streamlit Community Cloud:**
    *   Go to [share.streamlit.io](https://share.streamlit.io/) and sign up or log in, usually with your GitHub account.

3.  **Deploy New App:**
    *   Click on "New app".
    *   Choose "From existing repo".
    *   Select your GitHub repository.
    *   Specify the branch (e.g., `main` or `master`).
    *   Ensure the "Main file path" is correctly set to `streamlit_app.py` (or the path to your main script).
    *   Streamlit Cloud will attempt to auto-detect the Python version. If you have a `.python-version` file, it might use that. Otherwise, you can check advanced settings.
    *   Click "Deploy!".

4.  **Monitoring:**
    *   Streamlit Cloud will build the application, installing dependencies from `requirements.txt` and downloading the ML models. This might take some time.
    *   You can view the logs during deployment. Pay attention to any errors related to package installation or model downloading.
    *   The `torch --find-links` or `--index-url` in `requirements.txt` is important for it to pick the CPU version if that's intended.

5.  **Troubleshooting:**
    *   **Resource Limits:** Free tier has limits on memory and CPU. If your app is too resource-intensive (e.g., very large models, high traffic), it might be slow or unstable. The models chosen (`all-MiniLM-L6-v2` and `distilbart-cnn-6-6`) are relatively small, so they should generally work.
    *   **Dependency Conflicts:** Ensure `requirements.txt` is accurate. Sometimes ranges can cause issues; pinning to exact working versions can help.
    *   **Model Downloads:** Ensure the platform has internet access to download models from Hugging Face Hub during the build.

## Option 2: Deploying to Hugging Face Spaces

Hugging Face Spaces is excellent for ML-powered applications.

1.  **Push to GitHub (Optional but Recommended) or Upload Manually:**
    *   You can link a GitHub repo or upload files directly.

2.  **Create a New Space:**
    *   Log in to [huggingface.co](https://huggingface.co/).
    *   Go to "Spaces" and click "Create new Space".
    *   **Space name:** Choose a name.
    *   **License:** Select a license (e.g., MIT).
    *   **SDK:** Choose "Streamlit".
    *   **Space hardware:** Free tier is usually CPU. You can choose more powerful hardware if needed (paid).
    *   **Public/Private:** Choose public for free hosting.

3.  **Configure Files:**
    *   **If using Git:** Provide your GitHub repo URL. It will clone it.
    *   **If uploading manually:** After creating the space, you'll be prompted to upload files.
    *   Ensure your `streamlit_app.py` is the main application file.
    *   Your `requirements.txt` will be used to install dependencies.
    *   You might need to specify the Python version. You can do this by adding a `packages.txt` file and including something like `python3.12` if the default is different, or check Space settings. Often, Hugging Face Spaces handle Python environments well based on `requirements.txt`.
    *   Hugging Face Spaces is generally very good at caching models from the Hub.

4.  **App File:**
    *   Ensure Hugging Face Spaces knows your main Streamlit file is `streamlit_app.py`. This is usually the default if you select the Streamlit SDK.

5.  **Deployment:**
    *   The Space will build, install dependencies, and run your app. Monitor the logs for any issues.

## General Deployment Notes

*   **`requirements.txt` is Key:** A correct and complete `requirements.txt` is crucial. It's best generated from a clean virtual environment where only necessary packages for the project are installed (`pip freeze > requirements.txt`). The manually created one should be a good starting point.
*   **Python Version:** Ensure your chosen platform supports the Python version used for development (e.g., Python 3.12). You might need to specify this via a `runtime.txt` (Heroku, some buildpacks), a `.python-version` file (pyenv users, some platforms respect this), or platform-specific settings. For Streamlit Cloud, often it auto-detects or you can set it in advanced settings.
*   **Model Caching/Storage:** Models are downloaded on first run.
    *   Streamlit Community Cloud and Hugging Face Spaces usually handle caching of downloaded models well, but be mindful of storage limits on free tiers.
*   **API Rate Limits:** The Semantic Scholar API rate limits will still apply. If the deployed app gets a lot of traffic or users perform many searches rapidly, they might encounter 429 errors. For a production system, obtaining an API key from Semantic Scholar would be advisable.
*   **Environment Variables:** If you were to use API keys or other secrets, you'd need to configure them as environment variables on the deployment platform, not hardcode them. (Not applicable for this project currently as Semantic Scholar API is used anonymously).

Good luck with the deployment!
