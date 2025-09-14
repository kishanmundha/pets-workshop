import os
from typing import Dict, List, Any, Optional
from flask import Flask, jsonify, Response, request
from models import init_db, db, Dog, Breed
from models.dog import AdoptionStatus

# Get the server directory path
base_dir: str = os.path.abspath(os.path.dirname(__file__))

app: Flask = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(base_dir, "dogshelter.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database with the app
init_db(app)

@app.route('/api/dogs', methods=['GET'])
def get_dogs() -> Response:
    breed_id_param: Optional[str] = request.args.get('breed_id')
    available_only_param: Optional[str] = request.args.get('available_only')

    query = db.session.query(
        Dog.id,
        Dog.name,
        Breed.name.label('breed'),
        Dog.status
    ).join(Breed, Dog.breed_id == Breed.id)

    if breed_id_param:
        try:
            breed_id_int = int(breed_id_param)
            query = query.filter(Dog.breed_id == breed_id_int)
        except ValueError:
            # Ignore invalid breed_id; could also return 400
            pass

    if available_only_param and available_only_param.lower() in ['1', 'true', 'yes', 'on']:
        query = query.filter(Dog.status == AdoptionStatus.AVAILABLE)

    dogs_query = query.all()

    dogs_list: List[Dict[str, Any]] = [
        {
            'id': dog.id,
            'name': dog.name,
            'breed': dog.breed
        }
        for dog in dogs_query
    ]

    return jsonify(dogs_list)

@app.route('/api/dogs', methods=['POST'])
def create_dog() -> tuple[Response, int] | Response:
    data = request.get_json(silent=True) or {}
    required_fields = ['name', 'breed_id', 'gender']
    missing = [f for f in required_fields if f not in data or data[f] in (None, '')]
    if missing:
        return jsonify({'error': f"Missing required fields: {', '.join(missing)}"}), 400

    try:
        breed_id = int(data['breed_id'])
    except (ValueError, TypeError):
        return jsonify({'error': 'breed_id must be an integer'}), 400

    breed: Breed | None = db.session.get(Breed, breed_id)
    if not breed:
        return jsonify({'error': 'Breed not found'}), 404

    # Optional fields
    age = data.get('age')
    if age is not None:
        try:
            age = int(age)
        except (ValueError, TypeError):
            return jsonify({'error': 'age must be an integer'}), 400

    description = data.get('description')
    status_raw = data.get('status')
    status_enum = AdoptionStatus.AVAILABLE
    if status_raw:
        try:
            if status_raw.upper() in AdoptionStatus.__members__:
                status_enum = AdoptionStatus[status_raw.upper()]
            else:
                status_enum = next(s for s in AdoptionStatus if s.value.lower() == str(status_raw).lower())
        except (StopIteration, KeyError):
            return jsonify({'error': f'Invalid status: {status_raw}'}), 400

    dog = Dog(
        name=data['name'],
        breed_id=breed_id,
        age=age,
        gender=data['gender'],
        description=description,
        status=status_enum
    )

    try:
        db.session.add(dog)
        db.session.commit()
    except Exception as e:  # Broad catch to rollback and surface error
        db.session.rollback()
        return jsonify({'error': f'Failed to create dog: {str(e)}'}), 400

    return jsonify({'id': dog.id, 'name': dog.name, 'breed': breed.name}), 201

@app.route('/api/dogs/<int:id>', methods=['GET'])
def get_dog(id: int) -> tuple[Response, int] | Response:
    # Query the specific dog by ID and join with breed to get breed name
    dog_query = db.session.query(
        Dog.id,
        Dog.name,
        Breed.name.label('breed'),
        Dog.age,
        Dog.description,
        Dog.gender,
        Dog.status
    ).join(Breed, Dog.breed_id == Breed.id).filter(Dog.id == id).first()
    
    # Return 404 if dog not found
    if not dog_query:
        return jsonify({"error": "Dog not found"}), 404
    
    # Convert the result to a dictionary
    dog: Dict[str, Any] = {
        'id': dog_query.id,
        'name': dog_query.name,
        'breed': dog_query.breed,
        'age': dog_query.age,
        'description': dog_query.description,
        'gender': dog_query.gender,
        'status': dog_query.status.name
    }
    
    return jsonify(dog)

@app.route('/api/dogs/<int:id>/status', methods=['PATCH'])
def update_dog_status(id: int) -> tuple[Response, int] | Response:
    payload = request.get_json(silent=True) or {}
    new_status = payload.get('status')
    if not new_status:
        return jsonify({'error': 'status is required'}), 400
    # Normalize case: allow either enum name or value
    try:
        # Accept both uppercase enum names and title-case values
        if new_status.upper() in AdoptionStatus.__members__:
            status_enum = AdoptionStatus[new_status.upper()]
        else:
            # Try match by value string
            status_enum = next(s for s in AdoptionStatus if s.value.lower() == str(new_status).lower())
    except StopIteration:
        return jsonify({'error': f'Invalid status: {new_status}'}), 400
    except KeyError:
        return jsonify({'error': f'Invalid status: {new_status}'}), 400

    dog: Dog | None = db.session.get(Dog, id)
    if not dog:
        return jsonify({'error': 'Dog not found'}), 404

    dog.status = status_enum
    db.session.commit()

    return jsonify({'id': dog.id, 'status': dog.status.name}), 200

@app.route('/api/breeds', methods=['GET'])
def get_breeds() -> Response:
    # Query all breeds
    breeds_query: List[Breed] = db.session.query(Breed.id, Breed.name).all()
    
    # Convert the result to a list of dictionaries
    breeds_list: List[Dict[str, Any]] = [
        {
            'id': breed.id,
            'name': breed.name
        }
        for breed in breeds_query
    ]
    
    return jsonify(breeds_list)

if __name__ == '__main__':
    app.run(debug=True, port=5100) # Port 5100 to avoid macOS conflicts