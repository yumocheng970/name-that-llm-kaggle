## 1. Kaggle
1. Join the [Name That LLM](https://www.kaggle.com/competitions/name-that-llm) competition and accept the rules.
2. Accept the team invite (or join the team) on Kaggle.
3. Download the data from the competition's **Data** tab.
## 2. Google Drive (data)
Each person keeps the data in **their own** Drive. The data is **not** in this repo.
 
Create this exact folder path in your Drive and put the 3 files inside:
 
```
My Drive/
  CS6140/
    name-that-llm-data/
      train.csv
      test.csv
      sample_submission.parquet
```
 
- Names must match **exactly**, including upper/lower case (`CS6140`, not `cs6140`).
- Keep the original Kaggle file names. Do not rename them.
In Colab, this path is:
```
/content/drive/MyDrive/CS6140/name-that-llm-data/
```
 
## 3. GitHub access
1. Accept the collaborator invite for this repo (check your email or GitHub notifications).
2. Create a personal access token so Colab can clone this private repo:
   - GitHub → Settings → Developer settings → Personal access tokens → **Tokens (classic)**
   - Scope: **repo**
   - Set an expiration date (for example, 90 days).
   - Copy the token. You will not see it again.
   Note: a fine-grained token does not work for a repo you only collaborate on.
   It only works for repos you own.
## 4. Colab secret
1. In Colab, click the **key icon (Secrets)** in the left sidebar.
2. Add a new secret: name `GH_TOKEN`, value = your token.
3. Turn on **Notebook access** for it.
**Never paste the token into a notebook cell.** Notebooks are saved to GitHub.
 
## 5. Setup cell
Put this at the top of every notebook:
 
```python
from google.colab import drive, userdata
drive.mount("/content/drive")
DATA_DIR = "/content/drive/MyDrive/CS6140/name-that-llm-data"
 
token = userdata.get("GH_TOKEN")
!git clone -q https://{token}@github.com/yumocheng970/name-that-llm-kaggle.git
%cd name-that-llm-kaggle
from utils import *
```
 
## 6. Check that it works
Run the setup cell. If all of these are true, you're done:
- Drive mounts without errors.
- The repo clones without errors.
- `from utils import *` runs without errors.
- `!ls "{DATA_DIR}"` shows the 3 data files.
