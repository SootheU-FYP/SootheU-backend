FROM python:3.13-slim

#prevent puthon from writing pyc files
ENV PYTHONDONTWRITEBYTECODE=1
#prevent python from buffering output
ENV PYTHONUNBUFFERED=1

WORKDIR /app

#system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

#install pipenv
RUN pip install --no-cache-dir pipenv

#copy dependency files
COPY Pipfile Pipfile.lock ./

#install python dependencies system-wide
RUN pipenv install --system --deploy

#copy project files
COPY . .

#collect static files
RUN python manage.py collectstatic --noinput

#expose port 8000
EXPOSE 8000

#run the application
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "config.asgi:application"]