# EngList

Construction work management system built with Django, featuring a Kanban-style board to track status, an image for each work, and a REST API next to the web interface.

The project uses a single `core` app that serves both the web views and the API endpoints under separate URL namespaces — `/` for the Django templates and `/api/v1/` for the DRF endpoints. Image URLs in the API are returned as absolute URIs, ready to be used by other applications.

> The interface is in Brazilian Portuguese.

---

## Features

| Feature        | Description                                                                                          |
| -------------- | ---------------------------------------------------------------------------------------------------- |
| Kanban Board   | Works organized into four columns: Not Started, In Progress, Completed, and Stalled                  |
| Work CRUD      | Create, edit, review, and delete construction works with title, description, date, image, and status |
| Image Upload   | Image per work entry stored in the `media/` directory via Pillow                                     |
| Work Review    | Dedicated detail page for each work with full image display                                          |
| REST API       | DRF endpoints for listing, adding, updating, and removing works; the image is read-only              |
| Authentication | Login required on every page and API endpoint; only superusers have access                           |

---

## API Endpoints

| Method | Endpoint                        | Description         |
| ------ | ------------------------------- | ------------------- |
| GET    | `/api/v1/obras/listar/`         | List all works      |
| PUT    | `/api/v1/obras/adicionar/`      | Add a new work      |
| POST   | `/api/v1/obras/atualizar/<id>/` | Update a work by ID |
| DELETE | `/api/v1/obras/remover/<id>/`   | Remove a work by ID |

The API requires a superuser, through Basic authentication or the session of whoever logged in on the website:

```bash
curl -u username http://127.0.0.1:8000/api/v1/obras/listar/
```

Invalid data returns 400, and an ID that does not exist returns 404.

Example body for adding or updating:

```json
{
  "titulo": "Street paving",
  "descricao": "First block",
  "data_obra": "2026-07-27",
  "status": "em-andamento"
}
```

`status` accepts `nao-iniciada`, `em-andamento`, `concluida` and `paralisada`.

---

## Screenshots

| Kanban board | Register work |
| --- | --- |
| ![Kanban board](docs/screenshots/lista.png) | ![Register work](docs/screenshots/cadastro.png) |

| Login |
| --- |
| ![Login](docs/screenshots/login.png) |

---

## Project Structure

```
├── core/                      # Main app
│   ├── models.py              # Obra model (title, description, date, image, status)
│   ├── forms.py               # ObraForm with date picker and status selector
│   ├── views.py               # Web views and API endpoints
│   ├── permissions.py         # Restricts the API to superusers
│   ├── tests.py               # Access and API tests
│   ├── serializers.py         # DRF serializer with absolute image URL
│   └── urls_api.py            # API routes (/api/v1/)
├── diario_de_obras/           # Django project config
│   ├── settings.py
│   └── urls.py
├── templates/                 # HTML templates
│   ├── login.html
│   ├── obras_listar.html      # Kanban board
│   ├── obras_cadastrar.html
│   ├── obras_editar.html
│   ├── obras_excluir.html
│   └── obras_revisar.html
├── static/
│   ├── css/                   # Per-page stylesheets
│   └── img/                   # Icons and logo
├── media/                     # Uploaded work images
├── docs/
│   └── screenshots/           # Project screenshots
├── manage.py
└── requirements.txt
```

---

## Technologies

**Backend**

- Python 3.12 or newer
- Django 6.0
- Django REST Framework 3.17
- django-cors-headers 4.9
- Pillow 12.3

**Frontend**

- HTML5
- CSS3 (per-page stylesheets, no framework)
- JavaScript (vanilla)

**Database**

- SQLite (local development)

---

## How to Run

**1. Clone the repository**

```bash
git clone https://github.com/lucsemanoel/diario_de_obras.git
cd diario_de_obras
```

**2. Create and activate the virtual environment**

```bash
python -m venv venv
# Windows
.\venv\Scripts\Activate.ps1
# Linux/Mac
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Apply migrations**

```bash
python manage.py migrate
```

**5. Create a superuser**

```bash
python manage.py createsuperuser
```

**6. Start the server**

```bash
python manage.py runserver
```

Access at `http://127.0.0.1:8000/`

> The login page only takes superusers to the board. Use the credentials created in step 5.

---

## Tests

```bash
python manage.py test
```

The 8 tests cover who can access the pages and the API, adding, updating and removing works, invalid data, IDs that do not exist, and the image address.

---

## Known Limitations

- **Log out:** there is no log out button yet.
- **Development settings:** `DEBUG` is on, CORS accepts any origin and the `SECRET_KEY` is in the repository. Change all three before publishing the project.

---

## Authors

- [Lucas Emanoel da Silva Freitas](https://www.linkedin.com/in/lucas-emanoel-38a440238/)
- [Júlia Galvão](https://www.linkedin.com/in/júlia-galvão-644ab9270/)
- Allan Bezerra
- Thalles Hermínio

---

[Leia em Português](README.pt-br.md)
