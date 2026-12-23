# mavazizetu: A geo-restricted e-commerce site on AWS

A Django-based e-commerce website deployed on Amazon EC2, with a geographically restricted access architecture designed to allow visitors from selected countries in Africa and Asia.

**Project:** Mavazi Zetu – E-Commerce Website

**Cloud Provider:** Amazon Web Services (AWS)

**Deployment Region:** Africa (Cape Town) – af-south-1

**Application:** Django

**Deployment:** Docker Compose, Nginx and Gunicorn

**Live URL:** https://d1867aln8pg643.cloudfront.net/ ( taken offline to save costs)

Read the full write-up on Medium: [Deploying My First AWS Project: Building and Hosting Mavazi Zetu](https://medium.com/@muthonisheryl40/deploying-my-first-aws-project-building-and-hosting-mavazi-zetu-with-docker-ec2-and-cloudfront-60777fff45d9)

## Project Overview
This project was developed to address a cloud infrastructure scenario in which an e-commerce company wants to host its website on Amazon EC2 while restricting website access to visitors from Africa and Asia.

The solution uses AWS services to host the application, manage incoming traffic, associate a custom domain, and implement geographical access restrictions.

The main objective was not simply to deploy a website, but to understand how different AWS services work together to deliver an application securely and reliably.

## The problem

The e-commerce company required a website that:
- Is hosted on Amazon EC2 instances.
- Is accessible only to visitors from Africa and Asia.
- Has a registered domain name associated with the website.
- Can demonstrate geographical access restrictions using a VPN.
The challenge was to design and implement an AWS architecture that satisfies these requirements while keeping the deployment manageable and cost-conscious.

## Architecture
The proposed architecture uses Amazon Route 53 for DNS resolution, Amazon CloudFront for content delivery and geographical restrictions, and an EC2 instance as the application origin.

![Mavazi Zetu Architeture AWS](docs/screenshots/architecture.png)

### How the Architecture Works

**1. Domain resolution**

A visitor accesses the website through its configured custom domain. Amazon Route 53 manages the DNS records that direct the domain to the CloudFront distribution.

**2. CloudFront receives the request**

The request reaches Amazon CloudFront, which acts as the public entry point to the application. CloudFront provides HTTPS access and evaluates the geographical location associated with the incoming request.

**3. Geographical access control**

CloudFront checks the visitor's country against the configured geographical allowlist. Requests from selected countries are permitted to proceed, while requests from countries outside the allowlist are denied.

It is important to note that CloudFront geographical restrictions operate using individual country codes rather than automatically identifying entire continents. Therefore, the Africa and Asia requirement was implemented by selecting the relevant countries in the allowlist.

**4. Communication with the EC2 origin**

For requests that pass the geographical restriction, CloudFront forwards traffic to the EC2 instance. The EC2 security group controls access to the origin and permits HTTP traffic from CloudFront's managed origin-facing prefix list.

This configuration ensures that the application is accessed through CloudFront rather than directly through the EC2 public address.

**5. Request handling on EC2**

The Ubuntu EC2 instance runs the application through Docker Compose. Nginx receives incoming HTTP requests and forwards application requests to Gunicorn, which communicates with the Django application.

**6. Application processing and data storage**

Django processes the request, executes the relevant application logic, and interacts with the SQLite database where application data is stored. Nginx also handles the delivery of collected static files and uploaded media.


## AWS Infrastructure
The deployment uses a combination of AWS services and application technologies. Each component contributes to a particular part of the infrastructure.

| Service / Technology | Purpose |
|---|---|
| Amazon EC2 | Hosts the Django application. |
| Ubuntu Server | Provides the operating system for the EC2 instance. |
| Docker | Packages the application and its dependencies into containers. |
| Docker Compose | Manages the Django and Nginx services. |
| Nginx | Acts as the reverse proxy and handles incoming HTTP requests. |
| Gunicorn | Serves the Django application. |
| SQLite | Stores application data. |
| Amazon CloudFront | Provides content delivery and geographical access restrictions. |
| Amazon Route 53 | Manages DNS records for the custom domain. |
| Windscribe VPN | Supports geographical access testing. |

## Technology Stack
**Backend:** Python and Django

**Frontend:** HTML, CSS and JavaScript

**Database:** SQLite

**Containerization:** Docker and Docker Compose

**Web server:** Nginx

**Application server:** Gunicorn

**Cloud platform:** Amazon Web Services (AWS)

## Application Features
Mavazi Zetu is a clothing store designed to provide a simple shopping experience while demonstrating common e-commerce functionalities.

The website organizes products into categories for women, men and children. Visitors can browse product listings, view product descriptions and images, search for items, and explore discounted products.

Users can create accounts and authenticate before adding products to their shopping carts. The cart supports product quantities and calculates order totals using the applicable prices and discounts.

The checkout process collects customer and delivery information, records the order, and provides an order confirmation. This is a demonstration checkout workflow; actual payment gateway processing has not been integrated.

The application also includes stock management functionality. Products can be marked as low-stock or out-of-stock, and staff can manage products, review orders, upload product images, and update stock levels through an administrative dashboard.

**Key features include:**

1. Clothing categories for women, men and children.
2. Product listings with images and descriptions.
3. Product search functionality.
4. Discounted products and deals.
5. User registration and authentication.
6. Shopping cart functionality.
7. Checkout and order submission.
8. Product stock management.
9. Low-stock and out-of-stock notifications.
10. Administrative dashboard for managing products and orders.
11. Product restocking and restock notifications.

![Mavazi Zetu home page](docs/screenshots/home-page.png)

## Run locally
To run the site locally,the virtual environment needs to be activated using the *venv activate command*.Also inorder to run the server with the right dependencies,the requirements.txt was created and all dependencies were installed using the *install command*.
```bash
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```
![Site running locally](docs/screenshots/local-site.png)

## Deployment steps
Before deployment it's necessary to create a customized budget and also use a pricing calculator to estimate costs for services used in deployment.

![Budget and cost estimate](docs/screenshots/cost-estimated.png)

The deployment was completed in stages, beginning with application development and local testing before moving to AWS infrastructure configuration.

### Stage 1: Application Development

The Django application was first developed and tested locally. This involved creating the project structure, configuring the application settings, developing the product and order models, implementing authentication, and building the shopping cart and checkout functionality.

The application was also configured to use SQLite as its database. This provided a straightforward database setup for the demonstration project without requiring a separate database server.

### Stage 2: Containerization

After validating the application locally, Docker was introduced to package the application and its runtime dependencies.

A Dockerfile defined the application environment, while Docker Compose coordinated the Django application and Nginx services.

The deployment also used persistent Docker volumes for the SQLite database, static files and uploaded media. This allowed application data and files to remain available independently of individual container lifecycles.

The application was tested locally using:

```bash
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed
docker compose exec web python manage.py createsuperuser
```

The health endpoint was also used to confirm that the application was responding:

```bash
curl http://localhost/health/
```

### Stage 3: EC2 Provisioning and Server Configuration

An Ubuntu Server instance was provisioned on Amazon EC2 in the Africa (Cape Town) region.

The instance was configured with the necessary networking settings and storage. An Elastic IP address was associated with the instance to provide a consistent public address.

Docker, Docker Compose and Git were installed on the server. The application source code was then transferred from GitHub and configured for deployment.

Environment variables, including the Django secret key and application settings, were configured separately from the application source code.

![EC2 instance in Africa (Cape Town)](docs/screenshots/ec2-instance.png)

### Stage 4: Application Deployment

Once the server environment was ready, Docker Compose was used to build and start the application services.

The deployment included:

- The Django application running through Gunicorn.
- Nginx acting as the reverse proxy.
- SQLite storing application data.
- Persistent volumes for the database, static files and uploaded media.

The application health endpoint was checked from the server to confirm that the application was responding before proceeding with the CloudFront configuration.

### Stage 5: CloudFront Configuration

Amazon CloudFront was configured with the EC2 instance as its origin.

The origin protocol policy was configured as HTTP only, allowing CloudFront to communicate with the Nginx service running on the EC2 instance through HTTP. Viewer requests were configured to use HTTPS.

CloudFront was also configured with the appropriate origin request and caching policies for the application.

This introduced an additional layer between the website visitors and the EC2 instance, allowing incoming requests to be evaluated before they reached the application.

### Stage 6: Domain Configuration

A custom domain was not purchased, to keep the project at no cost. The domain name provided by CloudFront was used as the website's address. To use a custom domain, I would register one, create a Route 53 hosted zone, request an ACM certificate in US East (N. Virginia), add the domain as an alternate domain name on the distribution, and create an alias record.

### Stage 7: Geographical Restrictions

CloudFront geographical restrictions were configured using an allowlist containing selected country codes from Africa and Asia.

The configuration was applied through AWS CloudShell using the AWS CLI and `jq` to update the distribution's geographical restriction settings.Used the distribution_id provided during distribution creation.

The distribution was then checked to confirm that the geographical restriction configuration had been applied.

```bash
ID=YOUR_DISTRIBUTION_ID
CODES="DZ AO BJ BW BF BI CV CM CF TD KM CG CD CI DJ EG GQ ER SZ ET GA GM GH GN GW KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW ST SN SC SL SO ZA SS SD TZ TG TN UG ZM ZW EH RE YT SH
AF AM AZ BH BD BT BN KH CN CY GE HK IN ID IR IQ IL JP JO KZ KW KG LA LB MO MY MV MN MM NP KP OM PK PS PH QA SA SG KR LK SY TW TJ TH TL TR TM AE UZ VN YE"

aws cloudfront get-distribution-config --id $ID > config.json
jq --arg c "$CODES" '[$c | scan("[A-Z]{2}")] as $list
  | .DistributionConfig
  | .Restrictions.GeoRestriction = {RestrictionType: "whitelist", Quantity: ($list|length), Items: $list}' config.json > new.json
aws cloudfront update-distribution --id $ID --if-match $(jq -r .ETag config.json) --distribution-config file://new.json
```
The list was available in the security tab of my distribution listing all countries allowed to access Mavazizetu site.

![CloudFront geographic restriction allow list](docs/screenshots/geo-restriction.png)

### Stage 8: Network Access Control

The EC2 security group was configured to allow HTTP traffic from CloudFront's managed origin-facing prefix list.

This was important because CloudFront needs to communicate with the EC2 origin, and allowing only the developer's personal IP address would prevent CloudFront from reaching the application.

After confirming that CloudFront could successfully access the origin, the temporary HTTP inbound rule for the personal IP address was removed. SSH access remained restricted to the administrator's IP address.

This ensured that website traffic passed through CloudFront, where the geographical restrictions could be enforced

## Test results
Testing was carried out at both the application and infrastructure levels.

At the application level, the health endpoint was used to confirm that Django was responding. Docker Compose was also used to inspect the running containers and review application logs.

At the infrastructure level, the CloudFront distribution was tested to confirm that it could communicate with the EC2 origin. The custom domain was also checked to verify that it directed traffic to the distribution.

![Connectivity tests in PowerShell](docs/screenshots/connectivity-tests.png)

VPN-based testing was used to demonstrate how the geographical restrictions respond to requests originating from different countries.

| Location | Expected | Result | Evidence |
|---|---|---|---|
| Kenya | Loads |Loaded | ![](docs/screenshots/kenya.png) |
| Hong Kong | Loads |Loaded | ![](docs/screenshots/hongkong.png) |
| Canada(Montreal)| Blocked |No access | ![](docs/screenshots/canada.png) |

## Challenges and fixes
This project involved several practical challenges that helped demonstrate the importance of troubleshooting during cloud deployment.

**Challenge 1: Nginx port conflict**
The challenge occurred when attempting to start Nginx directly on the Ubuntu server.

The service could not start because port 80 was already occupied by the Nginx container managed through Docker Compose.

The container was already publishing its port 80 to the EC2 host's port 80. Starting another Nginx service on the host therefore created a port conflict.

The issue was resolved by retaining the Docker-managed Nginx container as the application's reverse proxy instead of running a second Nginx instance directly on Ubuntu.

**Lesson learned:** It is important to understand where services are running and which ports they occupy before starting additional instances. Containerized services can expose their ports directly to the host.

**Challenge 2: CloudFront 504 Gateway Timeout**
One of the more significant deployment challenges occurred when the website was accessible directly through the EC2 public IP address, but requests through CloudFront returned a `504 Gateway Timeout` response.

The application itself was responding correctly, and the health endpoint returned HTTP 200 when accessed directly on the EC2 instance.

The investigation involved checking the EC2 instance status, Docker Compose containers, application health endpoint, CloudFront origin configuration, origin protocol policy and EC2 security group rules.

The root cause was identified in the EC2 security group's inbound HTTP rule. Access had initially been restricted to my personal IP address rather than allowing requests from CloudFront's origin-facing infrastructure.

As a result, CloudFront could not successfully communicate with the EC2 origin.

The issue was resolved by adding an inbound HTTP rule using the AWS-managed CloudFront origin-facing prefix list. Once the security group allowed CloudFront to reach the server, requests through the distribution succeeded.

**Lesson learned:** A working application on EC2 does not automatically mean that it is accessible through CloudFront. The connection between the content delivery network and its origin must also be configured and verified correctly.

This experience reinforced the importance of checking network access rules when troubleshooting gateway errors.

![CloudFront 504 error](docs/screenshots/cloudfront-504-error.png)

## Security notes and limits
Several security and architectural considerations were taken into account during the deployment.

- **Environment variables:** Sensitive configuration, including the Django secret key, is stored outside the source code and should not be committed to GitHub.
- **Security groups:** Inbound traffic is restricted so that web requests reach the application through CloudFront, while SSH access is limited to the administrator's IP address.
- **Geographical restrictions:** CloudFront uses country-level restrictions. This provides geographical access control but should not be treated as a replacement for authentication or application-level security.
- **Origin communication:** CloudFront communicates with the EC2 origin over HTTP in this deployment. HTTPS between CloudFront and the origin would provide an additional layer of transport encryption.
- **Database:** SQLite is used for this demonstration project. Although suitable for a relatively small application, it has limitations for a growing production e-commerce platform, particularly where concurrent writes and scaling are concerned.
- **VPN testing:** A VPN can change the apparent geographical location of a visitor, which is useful for demonstrating the configured access policy.


## Future improvements
Although the deployment demonstrates the required application and cloud infrastructure, several improvements could strengthen the solution further.

- Configure HTTPS between CloudFront and the EC2 origin.
- Evaluate Amazon RDS as a managed database option when moving beyond the SQLite demonstration setup.
- Introduce automated deployment through a CI/CD pipeline.
- Implement application and infrastructure monitoring using Amazon CloudWatch.
- Improve database backup and recovery procedures.
- Review production security settings, including secret management and application hardening.
- Consider storing uploaded product images in Amazon S3 for more scalable media storage.

## Cleanup
Cloud resources can continue to generate charges even when the application is not actively being used. Cost management was therefore an important consideration throughout the deployment.

A budget and cost estimate were considered before provisioning the infrastructure. Resources were also reviewed after testing to avoid unnecessary expenditure.

When the deployment is no longer required, the CloudFront distribution can be disabled and deleted, the EC2 instance terminated, and the allocated Elastic IP released. Any domain or Route 53 resources that are no longer needed should also be reviewed.

The deployed website was taken offline when it was no longer needed for testing in order to control ongoing AWS costs.

## Conclusion
Mavazi Zetu provided an opportunity to take a Django application beyond local development and deploy it using a combination of AWS infrastructure and containerization technologies.

The project demonstrated how Amazon EC2, Docker Compose, Nginx and Gunicorn can work together to host a web application, while CloudFront and Route 53 provide the public-facing access and domain configuration.

One of the most valuable aspects of the deployment was implementing geographical access restrictions and ensuring that the EC2 origin could only receive web traffic through CloudFront. Troubleshooting the 504 Gateway Timeout also highlighted how important network configuration is when connecting cloud services.

Overall, the project strengthened my practical understanding of cloud deployment, containerized applications, DNS configuration, reverse proxies, network access control and troubleshooting within AWS.


## Author
**Sheryl Muthoni**