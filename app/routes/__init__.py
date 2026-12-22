from flask import Blueprint, render_template, request, redirect, url_for
from app.models import Employee
from app import db
from datetime import datetime
from decimal import Decimal, InvalidOperation
from sqlalchemy.exc import DataError, IntegrityError

main = Blueprint('main', __name__)

MAX_SALARY = Decimal('99999999.99')


def parse_salary(value):
    if not value:
        return None

    try:
        salary = Decimal(value)
    except (InvalidOperation, TypeError):
        raise ValueError('Enter a valid salary.')

    if salary < 0:
        raise ValueError('Salary cannot be negative.')
    if salary > MAX_SALARY:
        raise ValueError('Salary must be 99,999,999.99 or less.')

    return salary


@main.route('/')
def home():
    employees = Employee.query.all()
    return render_template('index.html', employees=employees)

@main.route('/add', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        try:
            salary = parse_salary(request.form.get('salary'))

            employee = Employee(
                full_name=request.form['full_name'].strip(),
                email=request.form['email'].strip(),
                phone=request.form.get('phone', '').strip(),
                department=request.form.get('department', '').strip(),
                salary=salary,
                joining_date=datetime.strptime(
                    request.form['joining_date'], '%Y-%m-%d'
                ).date()
            )

            db.session.add(employee)
            db.session.commit()
            return redirect(url_for('main.home'))

        except ValueError as error:
            return render_template('add_employee.html', error=str(error), form=request.form)
        except IntegrityError:
            db.session.rollback()
            return render_template(
                'add_employee.html',
                error='An employee with this email address already exists.',
                form=request.form
            )
        except (DataError, InvalidOperation):
            db.session.rollback()
            return render_template(
                'add_employee.html',
                error='One or more employee values are outside the allowed range.',
                form=request.form
            )

    return render_template('add_employee.html')

@main.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_employee(id):
    employee = Employee.query.get_or_404(id)

    if request.method == 'POST':
        try:
            salary = parse_salary(request.form.get('salary'))

            employee.full_name = request.form['full_name'].strip()
            employee.email = request.form['email'].strip()
            employee.phone = request.form.get('phone', '').strip()
            employee.department = request.form.get('department', '').strip()
            employee.salary = salary
            employee.joining_date = datetime.strptime(
                request.form['joining_date'], '%Y-%m-%d'
            ).date()

            db.session.commit()
            return redirect(url_for('main.home'))

        except ValueError as error:
            return render_template('edit_employee.html', employee=employee, error=str(error))
        except IntegrityError:
            db.session.rollback()
            return render_template(
                'edit_employee.html',
                employee=employee,
                error='An employee with this email address already exists.'
            )
        except (DataError, InvalidOperation):
            db.session.rollback()
            return render_template(
                'edit_employee.html',
                employee=employee,
                error='One or more employee values are outside the allowed range.'
            )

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

    return render_template('index.html', employees=employees, keyword=keyword)
