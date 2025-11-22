# Project Overview

This repository is an AI+Sports data analysis and website system for swimming, including data preprocessing, models, and web front-end/back-end modules. Below is the folder structure, main file descriptions, and instructions for usage.

## Directory Structure

```
Code/
    Data Preprocessing/
        calculate.py
        plot.py
Website/
    web_videoleft_1.27/
        code/
            chat+predict.py
            static/
                css/
                download_data/
                img/
                js/
                uploaded_data/
                user_updata/
                video/
                backend/
        templates/
    tool/
        register/
        video_peformer/
        video_peformer2.0/
Data/
Model/
```

## Folder and Main File Descriptions

### Code/Data Preprocessing
- `calculate.py`: Data calculation and processing script.
- `plot.py`: Data visualization script.

### Website/web_videoleft_1.27
- `code/chat+predict.py`: Main backend program for the website, including chat and prediction features.
- `static/`: Static resources folder.
    - `css/`: Website style files.
    - `js/`: Front-end interaction scripts.
    - `uploaded_data/`, `user_updata/`, `download_data/`: User-uploaded and downloadable data files.
    - `backend/`: Test data for backend processing.
    - `img/`, `video/`: Image and video resources.
- `templates/`: Website page templates (HTML files), such as `dashboard.html`, `main.html`, etc.

### Website/tool
- `register/`: User registration and login pages and styles.
- `video_peformer/`, `video_peformer2.0/`: Video display and analysis pages and scripts.

### Data
- Stores raw or processed data files, e.g., `0302_new_data.csv`.

### Model
- Stores trained model files (if any).

## Usage Instructions

1. **Data Preprocessing**:
   - Go to `Code/Data Preprocessing/` and run `calculate.py` for data processing, `plot.py` for data visualization.

2. **Website Deployment and Running**:
   - Go to `Website/web_videoleft_1.27/code/` and run `chat+predict.py` to start the backend service.
   - Front-end pages are in the `templates/` folder, static resources are in the `static/` folder.
   - Users can upload data and view analysis results via the website.

3. **Tool Modules**:
   - The `tool/` folder contains auxiliary function pages, such as registration and video analysis.

4. **Data and Models**:
   - Data files are stored in `Data/`, model files are stored in `Model/`.

## Notes
- Please ensure all required Python dependencies are installed (e.g., Flask, pandas, numpy, etc.).
- Data and model files should be prepared and placed according to your needs.
- For further feature expansion, add scripts or pages in the corresponding modules.

---
For questions or suggestions, please contact the project maintainer.
