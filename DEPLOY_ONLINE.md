# Publish Sports IQ online (no local Python required)

1. Create or sign in to a GitHub account at https://github.com.
2. Create a new repository, for example `sports-iq`.
3. In that repository select **Add file > Upload files** and upload `app.py`, `requirements.txt`, and the `.streamlit/config.toml` configuration (you may add the configuration later if hidden folders are awkward to upload). Commit the changes.
4. Sign in at https://share.streamlit.io/ with GitHub.
5. Choose **Create app**, select the `sports-iq` repository, branch `main`, and main file path `app.py`, then deploy.
6. Once the app loads, click **Download / refresh all data** in its sidebar. This retrieves data at runtime, provided the upstream CSV URLs are available.

Important: This project was packaged without an end-to-end live test of upstream data downloads. A hosting service may restart or reset local files; the app may need to re-download data after a restart. The public dashboard is not a secure private storage service. Do not upload personal information or secrets.

If downloads fail, check the expanded errors in the sidebar. The source repository paths and CSV schemas may change.
