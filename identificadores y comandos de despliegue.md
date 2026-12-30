# Identificadores y comandos de despliegue

Región: `us-east-1`. La cuenta, las IP públicas y el nombre del bucket se han sustituido por marcadores.

## Identificadores

| Recurso | Valor |
| --- | --- |
| Instancia del despliegue final (30-12-2026) | `i-072c60ef4df75ceeb` (`t2.micro`) |
| Grupo de seguridad del despliegue final | `mi-grupo-seguridad`, `sg-03469d1d1b1b1b888` |
| AMI del despliegue final (Amazon Linux 2023) | `ami-03bb220679d2049ac` |
| Bucket del despliegue final | `tscd-p3-pabloherrera-web` |
| Instancia de la sesión original | `i-03e70b04777f4984b` (`t2.micro`) |
| Par de claves | `p3-ec2` |
| AMI del enunciado (sin paquete `python3`) | `ami-0ff8a91507f77f867` |
| AMI de Amazon Linux 2023 de la sesión original | `ami-0567589d25e06853e` |

## Clave SSH

```bash
aws ec2 create-key-pair --key-name p3-ec2 --query KeyMaterial --output text > p3-privada-ec2.pem
chmod 400 p3-privada-ec2.pem
# En Windows, chmod no restringe las ACL:
MSYS_NO_PATHCONV=1 icacls p3-privada-ec2.pem /inheritance:r
MSYS_NO_PATHCONV=1 icacls p3-privada-ec2.pem /remove "*S-1-5-32-545"
MSYS_NO_PATHCONV=1 icacls p3-privada-ec2.pem /grant:r "$USERNAME:R"
```

## Grupo de seguridad

```bash
aws ec2 create-security-group --group-name mi-grupo-seguridad --description "Permitir SSH y HTTP"
aws ec2 authorize-security-group-ingress --group-id <ID-GRUPO> --protocol tcp --port 22 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id <ID-GRUPO> --protocol tcp --port 5000 --cidr 0.0.0.0/0
```

## Instancia

```bash
# Primer lanzamiento (Amazon Linux 2018.03: "No package python3 available")
aws ec2 run-instances --image-id ami-0ff8a91507f77f867 --instance-type t2.micro --key-name p3-ec2 --security-group-ids <ID-GRUPO>

# Segundo lanzamiento (Amazon Linux 2023)
aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text
aws ec2 run-instances --image-id ami-0567589d25e06853e --instance-type t2.micro --key-name p3-ec2 --security-group-ids <ID-GRUPO>
ssh -i p3-privada-ec2.pem ec2-user@<IP-PUBLICA>
pip3 install Flask    # en la instancia
```

## Código en S3 (ejecutado en el equipo local)

```bash
aws s3 mb s3://<MI-BUCKET>
aws s3 cp web.zip s3://<MI-BUCKET>/artifacts/webservice.zip
aws s3 ls s3://$BUCKET/artifacts --recursive
aws s3 cp s3://$BUCKET/artifacts/webservice.zip .
unzip webservice.zip
```

## Ejecución del servicio (probada en el equipo local)

```bash
uv run python main.py
nohup uv run python main.py > output.log 2>&1 &
APP_PORT=9090 MODEL_COEF=3 MODEL_INTERCEPT=5 uv run python main.py
```

## Despliegue final en EC2

`$SG`, `$ID`, `$IP`, `$MI_IP` y `$BUCKET` guardan el grupo, la instancia, su IP pública, la IP propia y el bucket.

```bash
AMI=$(aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text)
aws ec2 run-instances --image-id $AMI --instance-type t2.micro --key-name p3-ec2 --security-group-ids $SG --iam-instance-profile Name=LabInstanceProfile

python -m zipfile -c webservice.zip webservice.py main_r2.py
aws s3 mb s3://$BUCKET
aws s3 cp webservice.zip s3://$BUCKET/artifacts/webservice.zip

ssh -i p3-privada-ec2.pem ec2-user@$IP "sudo yum install -y -q python3 python3-pip unzip"
ssh -i p3-privada-ec2.pem ec2-user@$IP "pip3 install --user Flask"
ssh -i p3-privada-ec2.pem ec2-user@$IP "aws s3 cp s3://$BUCKET/artifacts/webservice.zip ."
ssh -i p3-privada-ec2.pem ec2-user@$IP "unzip -o webservice.zip"
ssh -i p3-privada-ec2.pem ec2-user@$IP "nohup python3 webservice.py > output.log 2>&1 &"
curl http://$IP:5000
```

Respuesta: `Hola mundo!`, HTTP 200.

## Restricción del puerto 5000 (R3)

```bash
aws ec2 revoke-security-group-ingress --group-id $SG --protocol tcp --port 5000 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 5000 --cidr $MI_IP/32
```

## Limpieza

```bash
aws ec2 terminate-instances --instance-ids $ID
aws ec2 wait instance-terminated --instance-ids $ID
aws s3 rb s3://$BUCKET --force
aws ec2 delete-security-group --group-id $SG
aws ec2 delete-key-pair --key-name p3-ec2
```

La instancia quedó en `terminated` y los listados posteriores ya no muestran el bucket, el grupo ni el par de claves.
