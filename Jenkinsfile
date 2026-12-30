
pipeline {
    agent any

    environment {
        APP_HOST = '172.31.12.17'
        APP_DIR = '/home/ec2-user/sre-upi-monitoring'
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Jenkins has checked out the GitHub repository'
            }
        }

        stage('Remote Connection Test') {
            steps {
                sshagent(credentials: ['app-server-ssh']) {
                    sh '''
                        ssh -o StrictHostKeyChecking=accept-new \
                        ec2-user@${APP_HOST} \
                        "hostname && whoami"
                    '''
                }
            }
        }

        stage('Pull Latest Code') {
            steps {
                sshagent(credentials: ['app-server-ssh']) {
                    sh '''
                        ssh ec2-user@${APP_HOST} \
                        "cd ${APP_DIR} && git pull origin main"
                    '''
                }
            }
        }

        stage('Run Tests') {
            steps {
                sshagent(credentials: ['app-server-ssh']) {
                    sh '''
                        ssh ec2-user@${APP_HOST} \
                        "cd ${APP_DIR} && sudo docker compose exec -T api python -m pytest -v"
                    '''
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                sshagent(credentials: ['app-server-ssh']) {
                    sh '''
                        ssh ec2-user@${APP_HOST} \
                        "cd ${APP_DIR} && sudo docker compose build api"
                    '''
                }
            }
        }
    }
}

