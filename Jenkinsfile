// Jenkins declarative pipeline - same stages as GitHub Actions.
// Jenkins runs in Docker (docker-compose.jenkins.yml) and uses the host Docker engine,
// so every tool (Gitleaks, Node, SonarScanner, Trivy, Playwright, Selenium) runs in its own container.
pipeline {
  agent any

  options {
    timestamps()
    timeout(time: 45, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '10'))
    disableConcurrentBuilds()
  }

  triggers {
    // GitHub webhooks cannot reach a laptop, so Jenkins polls GitHub every 2 minutes
    pollSCM('H/2 * * * *')
  }

  environment {
    DOCKERHUB_USER = 'mirayeaziz'
    TAG            = "${env.BUILD_NUMBER}"
    BACKEND_IMG    = "${DOCKERHUB_USER}/taskmanager-backend"
    FRONTEND_IMG   = "${DOCKERHUB_USER}/taskmanager-frontend"
    TEST_PROJECT   = "jenkins-test-${env.BUILD_NUMBER}"
    // Share the Jenkins workspace with tool containers
    RUN            = 'docker run --rm --volumes-from jenkins -w "$WORKSPACE"'
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
        sh 'git log -1 --oneline'
      }
    }

    stage('Secret Scan (Gitleaks)') {
      steps {
        sh "${RUN} zricethezav/gitleaks:latest detect --source . --redact --verbose"
      }
    }

    stage('Unit Tests + Dependency Audit') {
      steps {
        sh "${RUN}/app/backend node:22-alpine sh -c 'npm ci && npm test && npm audit --omit=dev --audit-level=critical'"
      }
    }

    stage('SonarQube Scan + Quality Gate') {
      steps {
        withCredentials([string(credentialsId: 'sonar-token', variable: 'SONAR_TOKEN')]) {
          sh '''
            docker run --rm --volumes-from jenkins -w "$WORKSPACE" --network ci-net \
              -e SONAR_HOST_URL=http://sonarqube:9000 -e SONAR_TOKEN \
              sonarsource/sonar-scanner-cli:latest \
              -Dsonar.projectBaseDir="$WORKSPACE" \
              -Dsonar.qualitygate.wait=true -Dsonar.qualitygate.timeout=300
          '''
        }
      }
    }

    stage('Build Docker Images') {
      steps {
        sh '''
          docker build -t $BACKEND_IMG:$TAG  -t $BACKEND_IMG:latest  app/backend
          docker build -t $FRONTEND_IMG:$TAG -t $FRONTEND_IMG:latest app/frontend
        '''
      }
    }

    stage('Trivy Image Scan') {
      steps {
        sh '''
          mkdir -p reports
          for img in $BACKEND_IMG $FRONTEND_IMG; do
            docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest image \
              --severity HIGH,CRITICAL --ignore-unfixed $img:$TAG | tee -a reports/trivy-report.txt
            # Gate: stop the pipeline if any CRITICAL vulnerability is found
            docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest image \
              --severity CRITICAL --ignore-unfixed --exit-code 1 --quiet $img:$TAG
          done
        '''
      }
    }

    stage('Automated UI Tests') {
      steps {
        sh '''
          printf "DOCKERHUB_USER=%s\\nTAG=%s\\nDB_PASSWORD=%s\\nJWT_SECRET=%s\\n" \
            "$DOCKERHUB_USER" "$TAG" "$(openssl rand -hex 16)" "$(openssl rand -hex 32)" > .env.test
          docker compose -p $TEST_PROJECT --env-file .env.test -f docker-compose.yml -f ci/docker-compose.test.yml up -d --wait --no-build
          NET=${TEST_PROJECT}_test-net

          echo "--- Playwright ---"
          docker run --rm --volumes-from jenkins -w "$WORKSPACE/tests/playwright" --network $NET --ipc=host \
            -e CI=true -e BASE_URL=http://frontend:8080 \
            mcr.microsoft.com/playwright:v1.66.1-noble sh -c 'npm ci && npx playwright test'

          echo "--- Selenium (remote Chrome) ---"
          docker run -d --name chrome-$TEST_PROJECT --network $NET --shm-size=2g selenium/standalone-chrome:latest
          sleep 8
          docker run --rm --volumes-from jenkins -w "$WORKSPACE" --network $NET \
            -e BASE_URL=http://frontend:8080 -e SELENIUM_REMOTE_URL=http://chrome-$TEST_PROJECT:4444 \
            python:3.12-slim sh -c 'pip install -q -r tests/selenium/requirements.txt && pytest tests/selenium -v --junitxml=reports/selenium.xml'
        '''
      }
    }

    stage('Push Images to Docker Hub') {
      when { branch 'main' }
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          sh '''
            if [ "$DH_TOKEN" = "not-set" ]; then
              echo "No Docker Hub token on this Jenkins. Push skipped (GitHub Actions publishes the images)."
              exit 0
            fi
            echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
            for img in $BACKEND_IMG $FRONTEND_IMG; do
              docker push $img:$TAG
              docker push $img:latest
            done
            docker logout
          '''
        }
      }
    }

    stage('Deploy (staging)') {
      when { branch 'main' }
      steps {
        sh '''
          printf "DOCKERHUB_USER=%s\\nTAG=%s\\nDB_PASSWORD=%s\\nJWT_SECRET=%s\\n" \
            "$DOCKERHUB_USER" "$TAG" "staging-$(openssl rand -hex 8)" "$(openssl rand -hex 32)" > .env.staging
          docker compose -p staging --env-file .env.staging -f docker-compose.yml -f ci/docker-compose.staging.yml up -d --wait --no-build
          docker compose -p staging ps
        '''
      }
    }
  }

  post {
    always {
      sh '''
        docker rm -f chrome-$TEST_PROJECT 2>/dev/null || true
        docker compose -p $TEST_PROJECT --env-file .env.test -f docker-compose.yml -f ci/docker-compose.test.yml down -v 2>/dev/null || true
        rm -f .env.test .env.staging
      '''
      junit allowEmptyResults: true, testResults: 'tests/playwright/test-results/junit.xml, reports/selenium.xml'
      archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**, tests/playwright/playwright-report/**'
    }
    success { echo 'Pipeline passed: code scanned, images built and scanned, tests green, deployed.' }
    failure { echo 'Pipeline FAILED - check the stage that is red (tests, quality gate or CRITICAL vulnerability).' }
  }
}
