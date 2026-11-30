pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    parameters {
        string(name: 'PYTHON_EXE', defaultValue: 'python', description: 'Python 3.11+ executable on the Windows agent. Use a path without surrounding quotes.')
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                script {
                    def revision = checkout(scm).GIT_COMMIT
                    env.RELEASE_REVISION = revision
                    env.IMAGE_TAG = "archive-intake-check:${env.BUILD_NUMBER}-${revision.take(12)}"
                    env.RELEASE_PACKAGE = "archive-intake-check-${env.BUILD_NUMBER}-${revision.take(12)}.zip"
                    echo "Checked out ${revision}"
                }
            }
        }

        stage('Install dependencies') {
            steps {
                bat '''
                    "%PYTHON_EXE%" --version || exit /b 1
                    "%PYTHON_EXE%" -m venv .venv || exit /b 1
                    ".venv\\Scripts\\python.exe" -m pip install -r requirements.txt
                '''
            }
        }

        stage('Unit tests') {
            steps {
                bat '".venv\\Scripts\\python.exe" -m pytest -q tests/test_component.py --junitxml=reports/unit.xml'
            }
            post {
                always {
                    junit 'reports/unit.xml'
                }
            }
        }

        stage('Integration tests') {
            steps {
                bat '".venv\\Scripts\\python.exe" -m pytest -q tests/test_cli.py --junitxml=reports/integration.xml'
            }
            post {
                always {
                    junit 'reports/integration.xml'
                }
            }
        }

        stage('Build Docker image') {
            steps {
                bat 'docker build --label org.opencontainers.image.revision=%RELEASE_REVISION% -t %IMAGE_TAG% .'
            }
        }

        stage('Container smoke test') {
            steps {
                bat 'docker run --rm %IMAGE_TAG%'
            }
        }

        stage('Archive release') {
            steps {
                bat 'git archive --format=zip --prefix=archive-intake-check/ --output=%RELEASE_PACKAGE% HEAD'
                archiveArtifacts artifacts: env.RELEASE_PACKAGE, fingerprint: true
            }
        }
    }
}
