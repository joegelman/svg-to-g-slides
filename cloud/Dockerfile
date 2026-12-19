# Icon library database, built from the pinned Iconify set packages (tools/icons/sets.lock.json).
FROM python:3.12-slim AS iconsdb
WORKDIR /b
COPY tools/icons/ ./tools/icons/
RUN python tools/icons/build_db.py --out /b/icons.db --cache /tmp/iconify

FROM python:3.12-slim

WORKDIR /app

# Inkscape for stroke-to-path preprocessing
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends inkscape \
    && rm -rf /var/lib/apt/lists/*

# Install deps first (layer cache)
COPY cloud/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy converter core + cloud service files
COPY svg_to_slides.py    ./svg_to_slides.py
COPY cloud/main.py       ./main.py
COPY cloud/drive.py      ./drive.py
COPY cloud/slides_clip.py ./slides_clip.py
COPY cloud/icons.py      ./icons.py
COPY cloud/mcp_server.py ./mcp_server.py
COPY mcp/tools.json      ./mcp_tools.json
COPY mcp/ui               ./mcp_ui
COPY deck/                ./deck/
COPY --from=iconsdb /b/icons.db ./data/icons.db
COPY cloud/static/       ./static/
COPY cloud/private/      ./private/

ENV PORT=8080
ENV DECK_FONT_CACHE=/tmp/svgslides-fonts
EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
