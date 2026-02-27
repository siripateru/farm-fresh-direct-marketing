# FarmFresh Direct Marketing

A full-stack Django e-commerce platform for direct farm produce sales.

## Tech Stack
- Python / Django
- Bootstrap 5
- SQLite (Local development)

## Features
- **Farmer Dashboard**: Upload products with images, manage stock, and track incoming orders.
- **Customer Shopping**: Search and filter produce by category.
- **Session Cart**: Add products to cart and checkout securely.
- **Order Tracking**: Customer order history and farmer order notifications.

## Setup Instructions

1.  **Clone the repository**:
    ```cmd
    git clone <repository-url>
    cd farmer-project
    ```

2.  **Install dependencies**:
    ```cmd
    pip install django pillow
    ```

3.  **Run Migrations**:
    ```cmd
    python manage.py makemigrations
    python manage.py migrate
    ```

4.  **Create a Superuser** (for admin access):
    ```cmd
    python manage.py createsuperuser
    ```

5.  **Run the Development Server**:
    ```cmd
    python manage.py run_server
    ```
    Visit `http://127.0.0.1:8000/` in your browser.

## Project Structure
- `farmfresh/`: Project configuration and settings.
- `store/`: Main application logic (models, views, templates).
- `media/`: Directory for uploaded product images.
- `static/`: Static assets (CSS/JS).

## License
MIT License
