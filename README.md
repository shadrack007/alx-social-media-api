## Introduction

# Social Media API

A backend API for a social media platform built with **Django** and **Django REST Framework (DRF)**.  
This API allows users to register, login, manage their profile, and will later support posts, likes, comments, follows,
and more.

---

## Features (Phase 1)

- Custom User model with **UUID as primary key**
- User registration with **strong password validation**
- Login using **JWT authentication**
- User profile management (view & update)
- Email and username uniqueness enforced

---

## 📂 Project Structure

## Installation & Setup

1. **Clone the repository**

```bash
git clone https://github.com/shadrack007/alx-social-media-api
cd alx-social-media-api
```

2. **Create Virtual environment & Variables**

```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
```

3. **Install Dependencies**

```bash
pip install -r requirements.txt
```

4. **Appy migrations**

```bash
python manage.py runserver 
```

5. **Run development server**

```bash
python manage.py runserver
```

http://127.0.0.1:8000/