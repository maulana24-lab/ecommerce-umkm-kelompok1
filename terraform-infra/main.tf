terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

# Mendefinisikan jaringan Docker untuk ekosistem E-Commerce UMKM Lokal
resource "docker_network" "ecommerce_net" {
  name = "ecommerce-umkm-tf-net"
}

# Mendefinisikan image aplikasi Flask (Peran A)
resource "docker_image" "app_image" {
  name         = "ecommerce-umkm-app:v1"
  keep_locally = true
}

# Mendefinisikan container aplikasi sebagai representasi IaC
resource "docker_container" "app_container" {
  name  = "app-umkm-tf"
  image = docker_image.app_image.image_id

  ports {
    internal = 5000
    external = 5001
  }

  networks_advanced {
    name = docker_network.ecommerce_net.name
  }

  env = [
    "RABBITMQ_HOST=rabbitmq",
    "RABBITMQ_QUEUE=antrean_invoice"
  ]
}