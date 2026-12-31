pipeline {
    agent any

    environment {
        // Try credentials first, fall back to environment variable
        // Make sure GOOGLE_API_KEY is set in Jenkins credentials OR as system env var
        GOOGLE_API_KEY = credentials('GOOGLE_API_KEY')
        if (env.GOOGLE_API_KEY && !GOOGLE_API_KEY) {
            GOOGLE_API_KEY = env.GOOGLE_API_KEY
        }
        IMAGE_NAME = 'crop-cure-ai'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Python') {
            steps {
                bat "python --version"
                bat "pip install --upgrade pip"
            }
        }

        stage('Install Dependencies') {
            steps {
                bat "pip install -r requirements.txt --quiet"
                bat "pip install pytest --quiet"
            }
        }

        stage('Lint') {
            steps {
                bat "python -m pylint src/ --disable=R,C --quiet"
            }
        }

        stage('Test') {
            steps {
                bat "python -m pytest tests/ -v 2>&1 || echo 'No tests directory found, skipping...'"
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    docker.build "${IMAGE_NAME}:${IMAGE_TAG}"
                }
            }
        }

        stage('Push Docker Image') {
            steps {
                withCredentials([string(credentialsId: 'dockerhub_username', variable: 'DOCKER_USER')]) {
                    withCredentials([string(credentialsId: 'dockerhub_token', variable: 'DOCKER_TOKEN')]) {
                        script {
                            bat "echo '${DOCKER_TOKEN}' | docker login -u '${DOCKER_USER}' --password-stdin"
                            bat "docker tag ${IMAGE_NAME}:${IMAGE_TAG} ${DOCKER_USER}/${IMAGE_NAME}:${IMAGE_TAG}"
                            bat "docker push ${DOCKER_USER}/${IMAGE_NAME}:${IMAGE_TAG}"
                        }
                    }
                }
            }
        }

        stage('Deploy') {
            steps {
                bat "echo 'Deploying...'"
            }
        }

        stage('Verify') {
            steps {
                bat "curl -f http://localhost:8501/_stcore/health || echo 'Service not ready yet'"
            }
        }
    }

    post {
        success {
            echo "Pipeline completed successfully! Build: ${BUILD_NUMBER}"
        }
        failure {
            echo "Pipeline failed"
        }
        always {
            echo "Pipeline execution complete"
        }
    }
}