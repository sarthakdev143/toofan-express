# EKS cluster for Toofan Express
resource "aws_eks_cluster" "toofan" {
  name     = var.eks_cluster_name
  role_arn = aws_iam_role.eks_cluster.arn
  version  = "1.29"

  vpc_config {
    subnet_ids = aws_subnet.private[*].id
  }

  enabled_cluster_log_types = ["api", "audit", "authenticator", "controllerManager", "scheduler"]
}

resource "aws_eks_node_group" "workers" {
  cluster_name    = aws_eks_cluster.toofan.name
  node_group_name = "toofan-workers"
  node_role_arn   = aws_iam_role.eks_nodes.arn
  subnet_ids      = aws_subnet.private[*].id

  instance_types = ["t3.large", "t3.xlarge"]
  disk_size      = 100

  scaling_config {
    desired_size = 3
    min_size     = 3
    max_size     = 20
  }

  labels = {
    environment = var.environment
  }
}

resource "aws_iam_role" "eks_cluster" {
  name = "toofan-eks-cluster"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "eks.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role" "eks_nodes" {
  name = "toofan-eks-nodes"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}
