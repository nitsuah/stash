FROM apify/actor-node:24

COPY --chown=myuser:myuser package*.json ./
COPY --chown=myuser:myuser compat ./compat
RUN npm --quiet set progress=false \
    && npm install --omit=dev --omit=optional \
    && npm cache clean --force

COPY --chown=myuser:myuser . ./

CMD ["node", "src/main.js"]
