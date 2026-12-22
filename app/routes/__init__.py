
from flask import Blueprint, render_template, request, redirect, url_for
from app.models import Employee
from app import db
from datetime import datetime

main = Blueprint('main', __name__)

@main.route('/')
def home():
    employees = Employee.query.all()
    return render_template('index.html', employees=employees)

@main.route('/add', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        employee = Employee(
            full_name=request.form['full_name'],
            email=request.form['email'],
            phone=request.form['phone'],
            department=request.form['department'],
            salary=request.form['salary'],
            joining_date=datetime.strptime(
                request.form['joining_date'], '%Y-%m-%d'
            ).date()
        )

        db.session.add(employee)
        db.session.commit()

        return redirect(url_for('main.home'))

    return render_template('add_employee.html')

@main.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_employee(id):
    employee = Employee.query.get_or_404(id)

    if request.method == 'POST':
        employee.full_name = request.form['full_name']
        employee.email = request.form['email']
        employee.phone = request.form['phone']
        employee.department = request.form['department']
        employee.salary = request.form['salary']
        employee.joining_date = datetime.strptime(
            request.form['joining_date'], '%Y-%m-%d'
        ).date()

        db.session.commit()
        return redirect(url_for('main.home'))

    return render_template('edit_employee.html', employee=employee)

@main.route('/delete/<int:id>', methods=['POST'])
def delete_employee(id):
    employee = Employee.query.get_or_404(id)

    db.session.delete(employee)
    db.session.commit()

    return redirect(url_for('main.home'))

@main.route('/search')
def search_employee():
    keyword = request.args.get('keyword', '')

    employees = Employee.query.filter(
        Employee.full_name.ilike(f'%{keyword}%')
    ).all()

    return render_template('index.html', employees=employees)
