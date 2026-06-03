// ============================================================================
// JENKINS PIPELINE SCRIPT FOR NETBIRD API FRAMEWORK
// 
// ⚠️ COPY THIS ENTIRE CONTENT
// 
// Usage: In Jenkins Web UI:
//   1. New Item → Pipeline
//   2. Under "Pipeline" section → Definition: "Pipeline script"
//   3. Paste this entire content into the script editor
//   4. Click Save
//   5. Build Now to start
//
// Parameters will be automatically created on first run
// ============================================================================

pipeline {
    agent any

    // ========================================================================
    // PARAMETERS - Configure these via Jenkins Web UI
    // ========================================================================
    parameters {
        string(
            name: 'NETBIRD_BASE_URL',
            defaultValue: 'https://api.netbird.io',
            description: 'NetBird Management API Base URL'
        )
        string(
            name: 'NETBIRD_API_TOKEN',
            defaultValue: '',
            description: 'NetBird Personal Access Token (PAT). Leave blank to use Jenkins credentials.'
        )
        string(
            name: 'TIMEOUT',
            defaultValue: '15',
            description: 'HTTP Request Timeout in seconds'
        )
        choice(
            name: 'TEST_SCOPE',
            choices: [
                'all',
                'instance',
                'identity_providers',
                'event_streaming',
                'jobs'
            ],
            description: 'Select which API domain tests to run'
        )
        booleanParam(
            name: 'RUN_CODE_QUALITY',
            defaultValue: true,
            description: 'Run code quality checks (linting, formatting)'
        )
        booleanParam(
            name: 'GENERATE_COVERAGE_REPORT',
            defaultValue: true,
            description: 'Generate and archive HTML coverage report'
        )
    }

    // ========================================================================
    // ENVIRONMENT VARIABLES
    // ========================================================================
    environment {
        // Build metadata
        BUILD_NAME = "${BUILD_NUMBER}"
        BUILD_TIMESTAMP = ""
        
        // Python configuration
        PYTHONUNBUFFERED = "1"
        PYTHONDONTWRITEBYTECODE = "1"
        PIP_NO_CACHE_DIR = "1"
        
        // Project paths
        TEST_DIR = "tests"
        COVERAGE_REPORT_DIR = "htmlcov"
        TEST_REPORT = "test-results.xml"
    }

    // ========================================================================
    // OPTIONS
    // ========================================================================
    options {
        buildDiscarder(logRotator(
            daysToKeepStr: '30',
            numToKeepStr: '50',
            artifactDaysToKeepStr: '7',
            artifactNumToKeepStr: '10'
        ))
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
    }

    // ========================================================================
    // STAGES
    // ========================================================================
    stages {
        // ====================================================================
        // STAGE 1: Validate Parameters
        // ====================================================================
        stage('Validate Parameters') {
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Validate Parameters"
                    echo "=========================================="
                    def buildTimestamp = sh(script: 'date +%Y%m%d_%H%M%S', returnStdout: true).trim()
                    env.BUILD_TIMESTAMP = buildTimestamp
                    echo "Build Name: ${BUILD_NAME}"
                    echo "Build Timestamp: ${buildTimestamp}"
                    echo "NetBird API URL: ${params.NETBIRD_BASE_URL}"
                    echo "Test Scope: ${params.TEST_SCOPE}"
                    echo "Run Code Quality: ${params.RUN_CODE_QUALITY}"
                    echo "Generate Coverage: ${params.GENERATE_COVERAGE_REPORT}"
                    echo "Timeout: ${params.TIMEOUT}s"
                    
                    // Validate API URL format
                    if (!params.NETBIRD_BASE_URL.startsWith('http')) {
                        error("❌ Invalid API URL. Must start with http:// or https://")
                    }
                    
                    // Validate timeout is numeric
                    if (!params.TIMEOUT.isNumber()) {
                        error("❌ Timeout must be a number")
                    }
                    
                    echo "✅ All parameters validated"
                }
            }
        }

        // ====================================================================
        // STAGE 2: Checkout Source
        // ====================================================================
        stage('Checkout Source') {
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Checkout Source"
                    echo "=========================================="
                }
                sh '''
                    if [ -d .git ]; then
                        echo "Repository already exists, fetching latest sources..."
                        git fetch --depth=1 origin main
                        git reset --hard origin/main
                    else
                        echo "Preparing clean workspace..."
                        find . -mindepth 1 -maxdepth 1 -exec rm -rf {} + || true
                        echo "Cloning repository..."
                        git clone --depth=1 https://github.com/parthaS-hazra/netbird.git .
                    fi
                '''
            }
        }

        // ====================================================================
        // STAGE 3: Setup Python Environment
        // ====================================================================
        stage('Setup Environment') {
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Setup Python Environment"
                    echo "=========================================="
                }
                
                sh '''
                    echo "Checking Python version..."
                    python3 --version
                    
                    echo "Creating virtual environment..."
                    if [ ! -d ".venv" ]; then
                        python3 -m venv .venv
                    fi
                    
                    . .venv/bin/activate
                    python3 -m pip install --upgrade pip setuptools wheel --quiet
                    echo "✅ Virtual environment ready"
                '''
            }
        }

        // ====================================================================
        // STAGE 3: Install Dependencies
        // ====================================================================
        stage('Install Dependencies') {
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Install Dependencies"
                    echo "=========================================="
                }
                
                sh '''
                    . .venv/bin/activate
                    
                    echo "Installing project dependencies..."
                    pip install -r requirements.txt --quiet
                    
                    echo "Installing test & coverage tools..."
                    pip install pytest pytest-cov pytest-xdist pytest-timeout coverage --quiet
                    
                    echo "✅ Dependencies installed"
                '''
            }
        }

        // ====================================================================
        // STAGE 4: Code Quality (Conditional)
        // ====================================================================
        stage('Code Quality') {
            when {
                expression { params.RUN_CODE_QUALITY == true }
            }
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Code Quality Analysis"
                    echo "=========================================="
                }
                
                sh '''
                    . .venv/bin/activate
                    
                    echo "Installing linting tools..."
                    pip install flake8 pylint black isort --quiet
                    
                    echo "Checking code formatting..."
                    black --check . --exclude ".venv" 2>/dev/null || echo "⚠️ Code needs formatting"
                    
                    echo "Checking import sorting..."
                    isort --check-only . --skip .venv 2>/dev/null || echo "⚠️ Imports need sorting"
                    
                    echo "Running linter..."
                    flake8 . --count --statistics --extend-ignore=E501,W503 --exclude=.venv 2>/dev/null || echo "⚠️ Linting issues found"
                    
                    echo "✅ Code quality check complete"
                '''
            }
        }

        // ====================================================================
        // STAGE 5: Create .env Configuration
        // ====================================================================
        stage('Configure API') {
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Configure API Parameters"
                    echo "=========================================="
                }
                
                sh '''
                    # Use parameter values or Jenkins credentials as fallback
                    API_TOKEN="${NETBIRD_API_TOKEN}"
                    
                    # If token not provided as parameter, try to get from Jenkins credentials
                    if [ -z "$API_TOKEN" ]; then
                        echo "⚠️ Token not provided as parameter, checking Jenkins credentials..."
                        # This would need credentials binding in the job config
                        # For now, we'll require it as a parameter
                        echo "❌ ERROR: NETBIRD_API_TOKEN parameter is required!"
                        exit 1
                    fi
                    
                    echo "Creating .env configuration..."
                    cat > .env << EOF
NETBIRD_BASE_URL=${NETBIRD_BASE_URL}
NETBIRD_API_TOKEN=${API_TOKEN}
TIMEOUT=${TIMEOUT}
EOF
                    
                    echo "✅ Configuration created"
                    echo "API URL: ${NETBIRD_BASE_URL}"
                    echo "Timeout: ${TIMEOUT}s"
                '''
            }
        }

        // ====================================================================
        // STAGE 6: Run Tests (Based on Scope)
        // ====================================================================
        stage('Run Tests') {
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Test Execution (Scope: ${params.TEST_SCOPE})"
                    echo "=========================================="
                }
                
                sh '''
                    . .venv/bin/activate
                    
                    TEST_SCOPE="${TEST_SCOPE}"
                    COVERAGE_ARGS=""
                    
                    # Build test selection
                    case "$TEST_SCOPE" in
                        "instance")
                            TEST_FILES="tests/test_instance.py"
                            COVERAGE_ARGS="--cov=api_objects.instance_api"
                            ;;
                        "identity_providers")
                            TEST_FILES="tests/test_identity_providers.py"
                            COVERAGE_ARGS="--cov=api_objects.identity_providers_api"
                            ;;
                        "event_streaming")
                            TEST_FILES="tests/test_event_streaming.py"
                            COVERAGE_ARGS="--cov=api_objects.event_streaming_api"
                            ;;
                        "jobs")
                            TEST_FILES="tests/test_jobs.py"
                            COVERAGE_ARGS="--cov=api_objects.jobs_api"
                            ;;
                        *)
                            TEST_FILES="tests/"
                            COVERAGE_ARGS="--cov=api_objects --cov=clients --cov=config"
                            ;;
                    esac
                    
                    echo "Running tests: $TEST_FILES"
                    
                    pytest $TEST_FILES \
                        -v \
                        -m "not e2e" \
                        --tb=short \
                        --junit-xml=test-results.xml \
                        $COVERAGE_ARGS \
                        --cov-report=xml:.coverage.xml \
                        --cov-report=html:htmlcov \
                        --timeout=30 \
                        --maxfail=5
                    
                    echo "✅ Test execution complete"
                '''
            }
        }

        // ====================================================================
        // STAGE 7: Coverage Analysis (Conditional)
        // ====================================================================
        stage('Coverage Report') {
            when {
                expression { params.GENERATE_COVERAGE_REPORT == true }
            }
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Coverage Analysis"
                    echo "=========================================="
                }
                
                sh '''
                    . .venv/bin/activate
                    
                    echo "Generating coverage summary..."
                    coverage report --omit=".venv/*" || true
                    
                    echo "✅ Coverage report generated at: htmlcov/index.html"
                '''
            }
        }

        // ====================================================================
        // STAGE 8: Archive Results
        // ====================================================================
        stage('Archive Results') {
            steps {
                script {
                    echo "=========================================="
                    echo "STAGE: Archive Results"
                    echo "=========================================="
                }
                
                // Archive test reports
                archiveArtifacts artifacts: 'test-results.xml', allowEmptyArchive: true
                
                // Archive coverage reports
                archiveArtifacts artifacts: 'htmlcov/**', allowEmptyArchive: true
                archiveArtifacts artifacts: '.coverage.xml', allowEmptyArchive: true
                
                // Publish JUnit test results
                junit testResults: 'test-results.xml', allowEmptyResults: true
                
                echo "✅ Results archived"
            }
        }

        // ====================================================================
        // STAGE 9: Generate Summary
        // ====================================================================
        stage('Build Summary') {
            steps {
                script {
                    echo "=========================================="
                    echo "BUILD SUMMARY"
                    echo "=========================================="
                    echo "Build: ${BUILD_NAME}"
                    echo "Build Timestamp: ${env.BUILD_TIMESTAMP ?: 'N/A'}"
                    echo "Status: ${currentBuild.result ?: 'IN PROGRESS'}"
                    echo "Duration: ${currentBuild.durationString ?: 'Calculating...'}"
                    echo "Artifacts: ${BUILD_URL}artifact/"
                    echo "=========================================="
                }
            }
        }
    }

    // ========================================================================
    // POST-BUILD ACTIONS
    // ========================================================================
    post {
        always {
            script {
                echo "Cleaning up sensitive files..."
                sh '''
                    if [ -f .env ]; then
                        rm -f .env
                    fi
                '''
            }
        }

        success {
            script {
                echo "✅ BUILD SUCCESSFUL"
                echo ""
                echo "📊 Reports:"
                echo "  • Test Results: ${BUILD_URL}testReport/"
                if (params.GENERATE_COVERAGE_REPORT) {
                    echo "  • Coverage Report: ${BUILD_URL}artifact/htmlcov/index.html"
                }
            }
        }

        failure {
            script {
                echo "❌ BUILD FAILED"
                echo ""
                echo "📋 Debug Info:"
                echo "  • Check logs: ${BUILD_URL}console"
                echo "  • Test results: ${BUILD_URL}testReport/"
                echo "  • Verify API URL: ${params.NETBIRD_BASE_URL}"
                echo "  • Verify API Token is valid"
            }
        }

        unstable {
            script {
                echo "⚠️ BUILD UNSTABLE"
                echo "Some tests may have failed or warnings detected"
                echo "Review: ${BUILD_URL}testReport/"
            }
        }
    }
}
