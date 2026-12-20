// =============================================================================
// Jenkinsfile: ha-unifi-signal (UniFi Network + client signal strength sensors)
// hassfest + core's UniFi tests + the fork's tests, on every push to the branch
// and weekly. Needs docker on the agent.
// =============================================================================

pipeline {
    agent { label 'untrusted' }

    parameters {
        string(name: 'BRANCH', defaultValue: 'main', description: 'Branch to test')
    }

    triggers {
        pollSCM('H/15 * * * *')
        cron('H 4 * * 1')
    }

    options {
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: "${params.BRANCH}",
                    url: 'https://github.com/d96moe/ha-unifi-signal.git'
            }
        }

        stage('hassfest') {
            steps {
                sh 'docker run --rm -v "$WORKSPACE":/github/workspace ghcr.io/home-assistant/hassfest:latest'
            }
        }

        stage('pytest') {
            steps {
                sh 'bash ci/run_tests.sh'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
        }
    }
}
