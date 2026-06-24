## Adaptive Machine Learning Framework for Precision-Driven Smart Irrigation Optimisation

This project is a complete **CSE AI/ML mini-project** demonstrating how to use **machine learning** and a **Flask web application** to perform **precision-driven smart irrigation optimisation**.

The system:

- Predicts whether irrigation is needed using a **Random Forest Classifier**
- Accepts data via **CSV dataset upload** and **manual input forms**
- Estimates **water amount required** and provides **smart irrigation suggestions**
- Visualizes key relationships with an interactive **Chart.js dashboard**

---

### 1. Project Structure

```text
smart-irrigation-ml
│
├── app.py                # Flask web application
├── train_model.py        # Script to train Random Forest model
├── model.pkl             # Saved trained model (generated after training)
├── dataset
│      irrigation_dataset.csv   # Sample irrigation dataset
├── templates
│      index.html         # Home + training + prediction page
│      dashboard.html     # Visualization dashboard
├── static
│      style.css          # Modern responsive UI styling
│      charts.js          # Chart.js chart configuration
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

---

### 2. Dataset Format

The dataset must be a **CSV** file with the following columns (case-insensitive):

- `soil_moisture` – Soil moisture percentage (%)
- `temperature` – Temperature in °C
- `humidity` – Relative humidity (%)
- `rainfall` – Rainfall in last 24 hours (mm)
- `soil_type` – Categorical (e.g., Sandy, Loam, Clay)
- `crop_type` – Categorical (e.g., Wheat, Rice, Maize)
- `irrigation` – Target label (0 = No irrigation required, 1 = Irrigation required)

A sample dataset is provided as `dataset/irrigation_dataset.csv`.

---

### 3. Setup and Run in Visual Studio Code

#### Step 1: Open the Project

1. Open **Visual Studio Code**.
2. Go to **File → Open Folder**.
3. Select the `smart-irrigation-ml` folder.

#### Step 2: Create and Activate a Virtual Environment (Recommended)

Open a terminal in VS Code (**Terminal → New Terminal**) and run:

```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\activate
```

You should see `(.venv)` in your terminal prompt once the environment is activated.

#### Step 3: Install Python Dependencies

In the activated virtual environment, run:

```bash
pip install -r requirements.txt
```

This installs Flask, scikit-learn, pandas, etc.

---

### 4. Train the Machine Learning Model

You can train the model in two ways:

#### Option A: From the Web Interface (Recommended)

1. Ensure there is a valid dataset at `dataset/irrigation_dataset.csv`.
2. Start the Flask server (see section 5).
3. Open the web app in your browser.
4. On the **Home / Train** page:
   - Use **Dataset Upload** to upload a new CSV if desired.
   - Click the **Train Model** button.
5. A success message with **validation accuracy** will be displayed, and `model.pkl` will be created.

#### Option B: From the Terminal

Run the training script directly:

```bash
python train_model.py
```

This reads `dataset/irrigation_dataset.csv`, trains the Random Forest model, prints validation accuracy, and saves `model.pkl`.

---

### 5. Run the Flask Web Application

With the virtual environment activated, run:

```bash
python app.py
```

You should see output similar to:

```text
* Running on http://127.0.0.1:5000 (Press CTRL+C to quit)
```

Open a browser and go to:

- `http://127.0.0.1:5000`

---

### 6. Using the Web Application

#### Page 1: Project Overview & Training (`/`)

- Shows project description and workflow.
- **Dataset Upload** section:
  - Upload a CSV file with the required columns.
  - The system validates the CSV.
- **Train Model** button:
  - Trains a **Random Forest Classifier**.
  - Displays validation accuracy.
- Status badges:
  - Show whether dataset and model are available.

#### Page 2: Manual Prediction (`/predict` or Home prediction section)

- Manual input form:
  - Soil Moisture (%)
  - Temperature (°C)
  - Humidity (%)
  - Rainfall (mm in last 24h)
  - Soil Type (optional)
  - Crop Type (optional)
- After clicking **Predict Irrigation**:
  - Output:
    - **Irrigation Decision** → Yes / No
    - **Water Amount Required** → Low / Medium / High with approximate liters
    - **Smart Irrigation Suggestions** → e.g., “Increase watering”, “Reduce irrigation due to rainfall”
  - Input summary is also displayed for clarity.

#### Page 3: Visualization Dashboard (`/dashboard`)

Interactive charts (via Chart.js):

1. **Soil Moisture Distribution**
2. **Temperature vs. Irrigation Requirement**
3. **Humidity vs. Irrigation Decision**
4. **Correlation Heatmap** (soil_moisture, temperature, humidity, rainfall, irrigation)

These help explain how environmental variables influence irrigation decisions and model behavior.

---

### 7. Technical Details (for Viva / Report)

- **Backend**: Python Flask
- **Model**: `RandomForestClassifier` from scikit-learn
  - Trained on cleaned and preprocessed dataset
  - Uses `ColumnTransformer` + `StandardScaler` + `OneHotEncoder`
- **Model Persistence**: Saved and loaded using `joblib` as `model.pkl`
- **Frontend**:
  - HTML + CSS (modern, responsive layout)
  - Chart.js for browser-side, interactive data visualizations
- **Features**:
  - Dataset upload and validation
  - Separate training step
  - Manual prediction
  - Rule-based water amount estimation and suggestions on top of ML output
  - Visualization dashboard

---

### 8. Customization Ideas

- Add more features (e.g., wind speed, solar radiation).
- Train a separate regression model to estimate exact water amount in liters.
- Compare Random Forest with other algorithms (SVM, XGBoost).
- Log all predictions for further analysis and model improvement.

---

### 9. Troubleshooting

- **ImportError / ModuleNotFoundError**: Make sure the virtual environment is activated and dependencies are installed with `pip install -r requirements.txt`.
- **CSV validation error**: Check that your CSV has all required columns with correct names.
- **Model not trained**: Ensure you have uploaded a dataset and clicked **Train Model**, or run `python train_model.py` first.

