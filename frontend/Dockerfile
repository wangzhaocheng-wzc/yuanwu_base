FROM registry.cn-hangzhou.aliyuncs.com/flowyun/node:24-bookworm-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm config set registry https://registry.npmmirror.com && npm ci --no-audit --fund=false
COPY . .
RUN npm run build
FROM registry.cn-hangzhou.aliyuncs.com/flowyun/node:24-bookworm-slim
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build /app ./
EXPOSE 3000
CMD ["npm", "run", "start"]
