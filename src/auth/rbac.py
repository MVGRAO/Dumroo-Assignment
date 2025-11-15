def check_user_role(user_roles, required_role):
    return required_role in user_roles

def filter_data_by_role(data, user_roles):
    filtered_data = []
    for entry in data:
        if check_user_role(user_roles, entry['role']):
            filtered_data.append(entry)
    return filtered_data

def apply_role_based_access(data, user):
    user_roles = user.get('roles', [])
    return filter_data_by_role(data, user_roles)