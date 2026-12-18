FROM node:22-alpine
WORKDIR /app

COPY package.json package.json
COPY package-lock.json package-lock.json

RUN npm ci --no-audit --no-fund

COPY . .
RUN npm run build
CMD ["sh", "-c", "cp -r /app/build/. /static/"]
