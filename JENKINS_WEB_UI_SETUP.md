# Jenkins Web UI Pipeline Setup - Quick Guide

## 🚀 Setup in 5 Minutes

### Step 1: Create a New Pipeline Job

1. Go to **Jenkins Dashboard** → Click **New Item**
2. Enter **Item name**: `NetBird-API-Tests`
3. Select **Pipeline** (not Freestyle Job)
4. Click **OK**

### Step 2: Add Build Parameters

1. Check **This project is parameterized**
2. Click **Add Parameter** (add each one below):

#### Parameter 1: API Base URL
```
Parameter type: String Parameter
Name: NETBIRD_BASE_URL
Default value: https://api.netbird.io
Description: NetBird Management API Base URL
```

#### Parameter 2: API Token
```
Parameter type: String Parameter
Name: NETBIRD_API_TOKEN
Default value: [leave blank]
Description: NetBird Personal Access Token (Required)
```

#### Parameter 3: Timeout
```
Parameter type: String Parameter
Name: TIMEOUT
Default value: 15
Description: HTTP Request Timeout in seconds
```

#### Parameter 4: Test Scope
```
Parameter type: Choice Parameter
Name: TEST_SCOPE
Choices (one per line):
  all
  instance
  identity_providers
  event_streaming
  jobs
Description: Select which API domain tests to run
```

#### Parameter 5: Code Quality Check
```
Parameter type: Boolean Parameter
Name: RUN_CODE_QUALITY
Default value: true
Description: Run code quality checks (linting, formatting)
```

#### Parameter 6: Generate Coverage Report
```
Parameter type: Boolean Parameter
Name: GENERATE_COVERAGE_REPORT
Default value: true
Description: Generate and archive HTML coverage report
```

### Step 3: Add Pipeline Script

1. Scroll down to **Pipeline** section
2. **Definition**: Select `Pipeline script` (NOT "Pipeline script from SCM")
3. Copy the **entire content** from `JENKINS_DIRECT_PIPELINE_SCRIPT.groovy`
4. Paste it into the **Script** text area
5. Click **Save**

### Step 4: Run Your First Build

1. Click **Build with Parameters**
2. Fill in the parameters:
   - **NETBIRD_BASE_URL**: `https://api.netbird.io` (or your API endpoint)
   - **NETBIRD_API_TOKEN**: Your NetBird PAT (e.g., `nbp_xxxxxxxxxxxxx`)
   - **TIMEOUT**: `15`
   - **TEST_SCOPE**: `all` (to run all tests)
   - **RUN_CODE_QUALITY**: ✓ (checked)
   - **GENERATE_COVERAGE_REPORT**: ✓ (checked)
3. Click **Build**
4. Monitor build progress in **Console Output**

---

## 📋 Pipeline Parameters Explained

| Parameter | Type | Example | Notes |
|-----------|------|---------|-------|
| `NETBIRD_BASE_URL` | String | `https://api.netbird.io` | Your NetBird API endpoint |
| `NETBIRD_API_TOKEN` | String | `nbp_xxxxxxxxxxxx` | **Required** - Get from NetBird dashboard |
| `TIMEOUT` | String | `15` | Seconds, increase if tests timeout |
| `TEST_SCOPE` | Dropdown | `all` | `all`, `instance`, `identity_providers`, `event_streaming`, or `jobs` |
| `RUN_CODE_QUALITY` | Boolean | ✓ | Enables linting/formatting checks |
| `GENERATE_COVERAGE_REPORT` | Boolean | ✓ | Generates HTML coverage report |

---

## 🎯 Common Build Scenarios

### Run All Tests with Coverage
```
NETBIRD_BASE_URL: https://api.netbird.io
NETBIRD_API_TOKEN: nbp_xxxxxxxxx
TEST_SCOPE: all
RUN_CODE_QUALITY: ✓
GENERATE_COVERAGE_REPORT: ✓
```

### Quick Test Run (No Quality Checks)
```
TEST_SCOPE: all
RUN_CODE_QUALITY: ☐ (unchecked)
GENERATE_COVERAGE_REPORT: ☐ (unchecked)
```

### Test Single Domain (e.g., Instance API)
```
TEST_SCOPE: instance
NETBIRD_API_TOKEN: nbp_xxxxxxxxx
```

### Test with Custom API Endpoint
```
NETBIRD_BASE_URL: https://custom-api.company.com
NETBIRD_API_TOKEN: nbp_xxxxxxxxx
```

---

## 📊 Pipeline Stages

```
1. Validate Parameters       ✓ Check URL format, timeout is numeric
2. Setup Environment         ✓ Create Python virtual environment
3. Install Dependencies      ✓ Install from requirements.txt
4. Code Quality             ✓ Linting & formatting (if enabled)
5. Configure API            ✓ Create .env with your parameters
6. Run Tests                ✓ Execute pytest with selected scope
7. Coverage Report          ✓ Generate HTML report (if enabled)
8. Archive Results          ✓ Save reports & artifacts
9. Build Summary            ✓ Display results
```

---

## 📈 Viewing Results

After each build, you can see:

### Test Results
```
Job → Build #N → Test Result
Shows:
  • Total tests passed/failed
  • Failed test details
  • Duration per test
  • Test history graph
```

### Coverage Report
```
Job → Build #N → Artifacts → htmlcov/index.html
Shows:
  • Overall coverage %
  • Per-file coverage
  • Line-by-line coverage
  • Branch coverage
```

### Console Logs
```
Job → Build #N → Console Output
Shows:
  • Full build logs
  • API requests/responses
  • Test output
  • Errors & warnings
```

---

## 🔐 Security Notes

✅ **Best Practices:**
- Token is **never** printed in logs (automatically masked)
- `.env` file is **automatically deleted** after build
- No credentials stored in pipeline script
- Each build uses fresh parameters

⚠️ **Important:**
- Don't share the full build URL with logs (contains token history)
- Rotate your NetBird API token monthly
- Restrict Jenkins access to authorized users only

---

## 🐛 Troubleshooting

### Build Fails: "NETBIRD_API_TOKEN parameter is required"
**Solution:** Provide a valid token in the `NETBIRD_API_TOKEN` field when building

### Build Fails: "Invalid API URL"
**Solution:** Ensure URL starts with `http://` or `https://`

### Tests Timeout
**Solution:** Increase `TIMEOUT` parameter (e.g., from 15 to 30)

### Python Version Error
**Solution:** Ensure `python3` and `python3 -m venv` are available on the agent

### ModuleNotFoundError: No module named 'pydantic'
**Solution:** Verify `requirements.txt` exists in workspace and pip install succeeds

### Coverage Report Empty
**Solution:** Enable `GENERATE_COVERAGE_REPORT` parameter in build

---

## 🚀 Next Steps

1. ✅ Create the pipeline job in Jenkins
2. ✅ Copy script from `JENKINS_DIRECT_PIPELINE_SCRIPT.groovy`
3. ✅ Paste into Jenkins Web UI
4. ✅ Save the job
5. ✅ Click **Build with Parameters**
6. ✅ Enter your NetBird API token
7. ✅ Click **Build** to start
8. ✅ Monitor build in Console Output

---

## 📞 Key Links

- **Test Results**: `${BUILD_URL}testReport/`
- **Coverage Report**: `${BUILD_URL}artifact/htmlcov/index.html`
- **Console Log**: `${BUILD_URL}console`
- **Artifacts**: `${BUILD_URL}artifact/`
- **Build History**: `${JOB_URL}`

---

## ⚡ Performance Tips

| Tip | Benefit |
|-----|---------|
| Set `TEST_SCOPE` to specific domain | Run only needed tests (faster) |
| Disable `RUN_CODE_QUALITY` | Saves ~30 seconds |
| Disable `GENERATE_COVERAGE_REPORT` | Saves ~20 seconds |
| Increase `TIMEOUT` only if needed | Default 15s is usually enough |

---

**That's it!** Your pipeline is now ready to use directly from Jenkins Web UI. 🎉
