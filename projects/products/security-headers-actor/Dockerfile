FROM apify/actor-node:24

COPY --chown=myuser:myuser package*.json ./
RUN npm --quiet set progress=false \
    && npm install --omit=dev \
    && npm cache clean --force

COPY --chown=myuser:myuser . ./

CMD ["node", "src/main.js"]
