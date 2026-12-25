# Azure Django Application Deployment

## Project Overview

This project documents the deployment of a containerized Django web application on **Microsoft Azure** using an Ubuntu Virtual Machine (VM), Docker, Docker Compose and Nginx.

The deployment demonstrates the process of provisioning cloud infrastructure, containerizing a web application, configuring network security and testing application accessibility from different geographical locations.

The project also explores Azure platform limitations, particularly the availability of geographical access restrictions through Azure Front Door on free/student subscriptions.

### Technologies Used

| Technology | Purpose |
|---|---|
| Microsoft Azure | Cloud infrastructure |
| Ubuntu Server | Virtual machine operating system |
| Django | Web application framework |
| Docker | Application containerization |
| Docker Compose | Container orchestration |
| Nginx | Reverse proxy and static file serving |
| Gunicorn | Django application server |
| SQLite | Application database |
| Git & GitHub | Version control and source code management |
| Azure Network Security Group | Network traffic control |
| Azure Front Door | Intended geographical access restriction |

---

## Deployment Architecture

The application is hosted on an Azure Ubuntu Virtual Machine. Docker Compose manages the Django and Nginx services, while persistent volumes maintain application data and uploaded files.

**Application request flow:**

```text
                 Internet Users
                       |
                       |
                Azure Public IP
                       |
                       |
             Network Security Group
                       |
                       |
                  Nginx (HTTP)
                       |
                       |
              Gunicorn Application
                       |
                       |
                Django Web App
                       |
                       |
                  SQLite DB
```

**Architecture Diagram:**

![Azure Diagram](doc/screenshoots/azure-django-deployment.drawio.png)


**Infrastructure components:**

- Azure Ubuntu Virtual Machine hosted in South Africa North.
- Static public IP address with Azure DNS label.
- Network Security Group controlling inbound traffic.
- Docker containers running Django and Nginx.
- Persistent storage for the database, static files and uploaded media.

---

## Deployment Steps

### Stage 1: Application Development

The Django application was developed and tested locally before deployment.

The application included:

- Database models.
- User authentication.
- Shopping cart functionality.
- Checkout functionality.
- SQLite database integration.

Local testing ensured that the application worked correctly before containerization and cloud deployment.

### Stage 2: Containerization

Docker and Docker Compose were used to package the Django application and Nginx into separate services.

Persistent Docker volumes were configured to maintain:

- SQLite database files.
- Collected static files.
- Uploaded media files.

The application was built and started using:

```bash
docker compose up --build
```

Database migrations were applied:

```bash
docker compose exec web python manage.py migrate
```

Initial application data was populated:

```bash
docker compose exec web python manage.py seed
```

A Django superuser account was created:

```bash
docker compose exec web python manage.py createsuperuser
```

The application health endpoint was tested locally:

```bash
curl http://localhost/health/
```

### Stage 3: Azure VM Provisioning

An Ubuntu Virtual Machine was provisioned in the **South Africa North** Azure region.

The following infrastructure configurations were completed:

- Created an Ubuntu-based Azure Virtual Machine.
- Attached a static public IP address.
- Configured the Azure DNS label:

  `mavazizetu.southafricanorth.cloudapp.azure.com`

- Installed Docker.
- Installed Docker Compose.
- Installed Git.
- Retrieved the application source code from GitHub.

**Azure VM provisioning evidence:**

![Azure Virtual Machine](docs/screenshots/azure-vm.png)

### Stage 4: Application Deployment

The application was deployed to the Azure Virtual Machine using Docker Compose.

The deployment consisted of:

1. Django running through Gunicorn.
2. Nginx configured as the reverse proxy.
3. SQLite database stored using persistent volumes.
4. Static files and uploaded media stored persistently.

Docker Compose was used to build and start the application services.

The health endpoint was checked directly on the VM to confirm that the application was responding before making it accessible externally.

### Stage 5: Network Security Group Configuration

An Azure Network Security Group (NSG) was configured to control inbound network traffic to the virtual machine.

The following inbound access policies were implemented:

| Protocol | Port | Access | Purpose |
|---|---:|---|---|
| TCP | 80 | Allow | HTTP web traffic |
| TCP | 22 | Allow restricted source | SSH administration |

SSH access was restricted to the administrator's public IP address to reduce unnecessary exposure.

HTTP traffic was permitted to allow external users to access the deployed application.


### Stage 6: Geographical Restrictions — Blocked

Azure Front Door was selected as the intended service for implementing geographical access restrictions.

However, the Azure free/student subscription returned a quota of zero for Azure Front Door.

As a result, the service could not be provisioned and geographical restrictions could not be implemented on the Azure deployment.

This was documented as an Azure subscription entitlement limitation rather than an application deployment failure.

The comparison with the AWS deployment demonstrated that geographical restrictions were available through Amazon CloudFront in the AWS environment.

---

## Test Results

The application was intended to be tested from different geographical locations to evaluate accessibility and geographical restriction behaviour.


**Note:** Azure geographical restrictions were not enforced because Azure Front Door could not be provisioned. Therefore, the Canadian blocking result should not be recorded as successful unless another restriction mechanism was implemented and verified.

---

## Challenges and Fixes

### Challenge 1: Azure Front Door Unavailable on the Subscription Tier

**Problem:**

Azure Front Door could not be provisioned because the free/student subscription returned a quota of zero for the service.

**Impact:**

The intended geographical access restriction could not be implemented.

**Resolution:**

The limitation was documented as a platform constraint. The Azure deployment was also compared with the AWS deployment, where CloudFront geographical restrictions were available.

### Challenge 2: Gunicorn Socket Permission on `/run`

**Problem:**

Gunicorn encountered permission issues when attempting to create or access its Unix socket under `/run`.

**Resolution:**

The socket directory permissions and ownership were reviewed to ensure that the Gunicorn process had the necessary access.

### Challenge 3: Nginx 403 Error on Static Files

**Problem:**

Nginx returned a 403 Forbidden response when attempting to serve static files.

**Resolution:**

Static file directory permissions and ownership were reviewed to ensure that the Nginx worker process could read the collected static files.

### Challenge 4: Django `ALLOWED_HOSTS` 400 Error

**Problem:**

Django returned an HTTP 400 Bad Request because the Azure public hostname was not included in the application's `ALLOWED_HOSTS` configuration.

**Resolution:**

The Azure DNS hostname was added to the Django allowed hosts configuration through environment variables.

### Challenge 5: HTTP-to-HTTPS Redirect

**Problem:**

HTTP-to-HTTPS redirection required additional configuration, but the deployment did not have a trusted SSL/TLS certificate configured.

**Resolution:**

The deployment remained HTTP-only. HTTPS was identified as a future improvement requiring a custom domain and trusted certificate.

---

## Security Notes and Limitations

### Environment Variables

Sensitive application configuration, including the Django secret key, was stored outside source control using environment variables.

### Network Security Group

Inbound traffic was restricted through Azure NSG rules.

SSH access was limited to the administrator's public IP address, while HTTP traffic was permitted for application access.

### Geographical Restrictions

Geographical restrictions were not enforced on Azure because the subscription did not provide the required Azure Front Door quota.

Consequently, the application remained accessible from any country through its public IP address, subject to the configured network security rules.

### Origin Communication

The deployment used HTTP without a trusted HTTPS certificate.

### Database

SQLite was used for demonstration purposes.

Although suitable for development and small-scale demonstrations, SQLite has limitations regarding concurrent writes, production workloads and horizontal scaling.

### VPN Testing

VPN connections can be used to test application accessibility from different geographical locations where geographical access policies are implemented.

---

## Future Improvements

The following improvements have been identified for a more production-ready deployment:

1. **Geographical Restrictions:** Implement Azure Front Door or another suitable access-control solution on an eligible subscription tier.
2. **HTTPS:** Configure a custom domain and trusted SSL/TLS certificate.
3. **Managed Database:** Evaluate Azure Database for PostgreSQL to improve scalability and database management.
4. **CI/CD Pipeline:** Implement automated deployment using GitHub Actions.
5. **Monitoring:** Integrate Azure Monitor and configure metric alerts.
6. **Media Storage:** Move uploaded media files to Azure Blob Storage.
7. **Production Hardening:** Improve application security, logging, backups and operational monitoring.

---

## Cleanup and Resource Management

After deployment and testing, the application was taken offline to control Azure infrastructure costs.

The following cleanup activities were identified:

- Stop or deallocate the Azure Virtual Machine.
- Release the static public IP address when no longer required.
- Delete the Network Security Group if it is no longer needed.
- Remove unused networking and supporting resources.
- Verify that no unnecessary billable resources remain.

---

## AWS and Azure Deployment Comparison

The project demonstrates how similar application architectures can be deployed across different cloud platforms.

| Component | AWS Equivalent | Azure Equivalent |
|---|---|---|
| Virtual Machine | Amazon EC2 | Azure Virtual Machine |
| Network Security | Security Groups | Network Security Groups |
| Public DNS | Route 53 | Azure Public IP DNS Label |
| Geographical Restrictions | CloudFront | Azure Front Door |
| Containerization | Docker | Docker |
| Reverse Proxy | Nginx | Nginx |
| Application Framework | Django | Django |

Although the core application architecture is portable, individual cloud services and subscription entitlements can affect deployment capabilities.

The most significant difference encountered was geographical restriction support: CloudFront was available in the AWS environment, while Azure Front Door could not be provisioned under the subscription used for this deployment.

---

## Conclusion

This project successfully demonstrates the deployment of a containerized Django application on Microsoft Azure using an Ubuntu Virtual Machine, Docker, Docker Compose, Gunicorn and Nginx.

It provided practical experience in cloud infrastructure provisioning, application containerization, network security configuration, remote deployment and troubleshooting.

The deployment also highlighted an important cloud engineering lesson: **cloud architecture may be portable, but service availability and subscription entitlements are not always equivalent across providers.**

By comparing AWS and Azure, the project provided practical insight into multi-cloud deployment strategies and the importance of understanding cloud service limitations when designing infrastructure.

---



**Project Focus:** Cloud Computing | Microsoft Azure | AWS | Docker | Django | Linux | Networking | Cloud Security | Multi-Cloud Deployment

## Author

**Author:** Clifford Karimi

Cloud  Enthusiast | IT Support Specialist | Aspiring Cloud Network Engineer

**Areas of Focus:** Microsoft Azure, AWS, Docker, Linux, Networking and Cloud Security.

**GitHub:** [@codekarimi](https://github.com/0xByteKarimi)
