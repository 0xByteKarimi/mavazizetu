---
title: "Deploying My First AWS Project: Building and Hosting Mavazi Zetu"
published: false
description: "Follow my journey deploying a Django e-commerce store on AWS using Docker, EC2, CloudFront and geographical access restrictions."
tags: aws, docker, django, devops
cover_image: https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/home-page.png
---

## Intro: the project and why I built it

Mavazi Zetu is the first in a series of AWS projects I'm building to learn cloud computing by doing, and to document on GitHub. It's a clothing e-commerce store built with Django, packaged with Docker, hosted on EC2 and served through CloudFront, which only allows visitors from selected countries in Africa and Asia.

I didn't want to just learn what AWS services do. I wanted to see how they work together on a real application, from preparing it locally to configuring the infrastructure that puts it online.

In this post I cover how I built the store, how it's deployed, how I tested the restriction with a VPN, and the problems I hit along the way.

## What I set out to build

Mavazi Zetu is a clothing store for women, men and children. Visitors can browse products, check the deals, view product details, create an account and manage a shopping cart through to checkout. Staff can manage stock.

The infrastructure requirements were:

- **Hosting:** the Django application runs on an Amazon EC2 instance.
- **Geographical access:** the site is accessible only from selected countries in Africa and Asia.
- **Public address:** I used the free domain name that CloudFront provides instead of buying a custom domain, to keep costs down.

![Mavazi Zetu home page](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/home-page.png)

## The architecture

Think of the architecture as a series of checkpoints. A visitor's request reaches CloudFront, which checks where it comes from. If it's allowed, CloudFront forwards it to the EC2 instance, where Nginx passes it to Gunicorn, which runs Django and talks to the SQLite database.

![Architecture diagram](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/architecture.png)

| Component | Role |
|---|---|
| CloudFront | Public entry point; applies the country allowlist |
| EC2 (Ubuntu, `af-south-1`) | Virtual server running the containers |
| Nginx | Reverse proxy; serves static files and uploaded images |
| Gunicorn + Django | Runs the application logic |
| SQLite | Stores products and orders, on a Docker volume |

I chose the Africa (Cape Town) region, `af-south-1`, for the server. Uploaded product images and collected static files are kept on persistent Docker volumes, which I explain below.

## Building the store

I built Mavazi Zetu with Django for the backend, and HTML, CSS and JavaScript for the interface. I focused on two sides: customers managing their shopping carts, and staff monitoring the store.

For customers, the cart lets them add products, review what they've chosen and see the total before checkout. Each cart action is a small Django view, which keeps the logic separate from the HTML.

![Shopping cart screenshot](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/view-cart.png)

For staff, I built a dashboard that shows orders, revenue and stock levels in one place. This is the view behind it:

```python
@staff_only
def overview(request):
    orders = Order.objects.all()
    context = {
        "order_count": orders.count(),
        "revenue": orders.aggregate(total=Sum("total"))["total"] or 0,
        "low_count": Product.objects.filter(stock__range=(1, 5)).count(),
        "out_count": Product.objects.filter(stock=0).count(),
        "needs": Product.objects.filter(stock__lte=5).order_by("stock", "name"),
        "recent": orders.order_by("-created")[:5],
    }
    return render(request, "store/dashboard/overview.html", context)
```

The `@staff_only` decorator limits the page to staff. The queries count orders, sum revenue (falling back to zero if there are none), flag products with one to five items left as low stock, and list out-of-stock items and the five most recent orders. Staff can also add products with images and restock from the dashboard.

![Staff dashboard screenshot](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/staff-dashboard.png)

## Containerizing the application with Docker

After testing locally, I added Docker before deploying. I wanted to make sure that an app working on my computer would work on another machine without rebuilding its environment by hand.

I used two pieces: a **Dockerfile** to build the Django image, and **Docker Compose** to run the containers together.

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
```

The `ENV` line stops Python writing `.pyc` files and makes output appear immediately in the container logs. There's no `CMD` here because the start command is defined in Compose.

Here's the relevant part of my `docker-compose.yml`:

```yaml
services:
  web:
    build: .
    env_file: .env
    environment:
      DB_PATH: /data/db.sqlite3
    command: sh -c "python manage.py migrate && python manage.py collectstatic --noinput && gunicorn config.wsgi --bind 0.0.0.0:8000 --workers 2"
    volumes:
      - db_data:/data
      - static_data:/app/staticfiles
      - media_data:/app/media
    restart: unless-stopped

  nginx:
    image: nginx:1.27-alpine
    ports:
      - "80:80"
    volumes:
      - ./deploy/nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - static_data:/app/staticfiles:ro
      - media_data:/app/media:ro
    depends_on:
      - web
    restart: unless-stopped

volumes:
  db_data:
  static_data:
  media_data:
```

A few things worth noting:

- **Secrets stay out of the code.** The `web` service loads sensitive settings from `.env`, so they never go into the repository.
- **Three steps at startup.** The container applies migrations, collects static files, then starts Gunicorn on port 8000.
- **Nginx is the front door.** It listens on port 80, forwards application requests to Django, and serves static files and uploaded media. I mounted its config and the shared volumes read-only with `:ro`.
- **`depends_on` only controls startup order.** It doesn't guarantee that Django is ready to receive requests.

### Keeping data when containers are replaced

A container's own storage disappears when the container is replaced. To keep the database and uploaded product images, I used three named volumes:

| Volume | Purpose |
|---|---|
| `db_data` | Stores the SQLite database at `/data/db.sqlite3` |
| `static_data` | Stores collected static files such as CSS and JavaScript |
| `media_data` | Stores uploaded product images |

These volumes live independently of the containers, so I can recreate the Django or Nginx container and the data is still there, as long as I don't delete the volumes. That mattered here because the store's products and images had to survive restarts.

### Building and testing

```bash
docker compose up --build
curl http://localhost/health/
```

A `200` response from the health endpoint confirmed that the application was responding.

## Deploying to AWS

Once the app worked locally in Docker, I deployed it in stages so I could check each part before moving on.

**1. Launch the EC2 instance**
**Where:** AWS Management Console.
I chose Ubuntu Server in the Africa (Cape Town) region, `af-south-1`, and set up storage and networking.

![EC2 instance in Africa (Cape Town)](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/ec2-instance.png)

**2. Configure the security group**
**Where:** AWS Management Console.
A security group is a virtual firewall. I allowed SSH from my administrator IP address so I could manage the server, and HTTP from CloudFront's managed origin-facing prefix list so CloudFront could reach the instance. I removed the temporary HTTP rule for my own IP, because I wanted traffic to go through CloudFront and not directly to the EC2 address.

**3. Prepare the server**
**Where:** EC2 terminal, over SSH.
I installed Docker, Docker Compose and Git, then pulled the code from GitHub. I created the `.env` file on the server so secrets like Django's secret key stayed out of the repository.

**4. Deploy the application**
**Where:** EC2 terminal.
I used Docker Compose to build and start Django with Gunicorn, Nginx, SQLite and the persistent volumes. Before moving on, I checked the health endpoint from the server.

**5. Assign an Elastic IP**
**Where:** AWS Management Console.
An Elastic IP is a static public IPv4 address. It gave the server a consistent address, so what CloudFront connects to would stay the same.

**6. Configure CloudFront**
**Where:** AWS Management Console.
I created a distribution with the EC2 instance as its origin, so CloudFront fetches content from the instance running Nginx. Visitors connect over HTTPS, and CloudFront talks to the origin over HTTP on port 80. I also set the caching and origin request policies the app needed.

**7. Use the CloudFront address**
I used the address CloudFront generates rather than buying a domain, which kept costs down and still let me test public access.

## Restricting access to Africa and Asia

This was one of the most interesting parts, because the goal wasn't just to put the site online but to control who could reach it.

CloudFront geo-restriction supports an allowlist (only listed countries get in) and a blocklist (listed countries are denied). I chose the **allowlist**, since the requirement was to permit only selected countries.

One detail I learned: CloudFront doesn't understand continents. Its restriction uses individual country codes, such as `KE` for Kenya and `HK` for Hong Kong, so I had to prepare a list of the country codes I wanted to allow.

I used AWS CloudShell with the AWS CLI and `jq` to fetch the distribution's configuration, add the country codes, update the restriction and apply the change. Then I checked the security settings to confirm the allowlist was in place.

![CloudFront geographical restriction allowlist](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/geo-restriction.png)

## Testing with a VPN

A configured restriction isn't proof it works, so I tested it with Windscribe VPN, which makes a request appear to come from another country.

| Location | Expected behaviour | Actual result |
|---|---|---|
| Kenya | Website should load | Loaded |
| Hong Kong | Website should load | Loaded |
| Canada (Montreal) | Access should be blocked | No access |

Kenya and Hong Kong could reach the site, and Canada was denied, so the restriction worked for the locations I tested.

![Test from Kenya](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/kenya.png)

![Test from Hong Kong](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/hongkong.png)

![Test from Canada](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/canada.png)

## Problems I hit and how I fixed them

Deployment didn't go exactly to plan. Two problems taught me the most.

### 1. Nginx port conflict

I tried to start Nginx directly on the Ubuntu server and it failed because port 80 was already in use. I'd forgotten that my Nginx container from Docker Compose was already publishing port 80 on the host, so two services were competing for the same port.

I fixed it by keeping the Docker-managed Nginx as the reverse proxy and not running a second one on the host.

**What I learned:** before starting a service, check what's already using the port. Containers can publish ports straight to the host.

### 2. CloudFront 504 Gateway Timeout

The app worked directly through the EC2 public IP, but through CloudFront I got a `504 Gateway Timeout`. Since the application itself was responding, I focused on the connection between CloudFront and the server and checked the origin settings, the origin protocol policy and the security group.

The cause was the security group's inbound HTTP rule. I'd restricted it to my own IP address, but the requests were coming from CloudFront, so they were blocked. I fixed it by allowing HTTP from the AWS-managed CloudFront origin-facing prefix list, and requests through the distribution started working.

**What I learned:** a site working directly on EC2 doesn't mean it works through CloudFront. The path between the distribution and its origin needs its own access rules.

![CloudFront 504 Gateway Timeout](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/cloudfront-504-error.png)

## What it costs

AWS resources can generate charges even when you aren't using them, so I estimated costs with the AWS pricing calculator and set up a budget before provisioning anything. The things I watched were the EC2 instance and its storage, the Elastic IP, CloudFront usage and data transfer, and anything left running after testing.

I didn't want to keep a demo running indefinitely, so I took the site offline once testing was complete. Deploying successfully is only half of the job. Monitoring and cleaning up costs matters just as much.

![Budget and cost estimate](https://raw.githubusercontent.com/Sherylmm/mavazizetu-aws/main/docs/screenshots/cost-estimated.png)

## What I learned

1. **Services work together.** EC2 and CloudFront each did one job, and the project only worked once I understood how they connect.
2. **Containers need planning.** Packaging the app was the easy part. Deciding where data lives and what happens on restart took more thought.
3. **Access control goes beyond "online".** Security groups and CloudFront restrictions both shape who can reach an application, and troubleshooting means checking the path between services, not just the app.

**Next, I'd like to:**

- Configure HTTPS between CloudFront and the EC2 origin.
- Try Amazon RDS in place of SQLite, and S3 for uploaded images.
- Automate deployment with CI/CD and write a CloudFormation template to make the infrastructure repeatable.

## Links

- **GitHub repository:** [Sherylmm/mavazizetu-aws](https://github.com/Sherylmm/mavazizetu-aws)
- **Live demo:** [d1867aln8pg643.cloudfront.net](https://d1867aln8pg643.cloudfront.net/) (currently offline to manage costs)

---

**Author: Sheryl Muthoni**