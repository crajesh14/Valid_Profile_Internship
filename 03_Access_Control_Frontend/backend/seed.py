from sqlalchemy import select

from database import (
    engine,
    roles,
    permissions,
    role_permissions,
    create_tables
)


# Default roles
DEFAULT_ROLES = {
    "Admin": "Administrator with full system access",
    "User": "Regular user with limited access"
}


# Default permissions
DEFAULT_PERMISSIONS = {
    "view_own_profile": "View own profile",
    "update_own_profile": "Update own profile",
    "view_all_users": "View all users",
    "create_user": "Create a new user",
    "update_any_user": "Update any user",
    "change_user_status": "Activate or deactivate users",
    "delete_user": "Delete users",
    "manage_roles": "Manage roles and permissions"
}


# Permissions assigned to each role
ROLE_PERMISSIONS = {
    "Admin": list(DEFAULT_PERMISSIONS.keys()),

    "User": [
        "view_own_profile",
        "update_own_profile"
    ]
}


def seed_database():

    create_tables()

    with engine.begin() as connection:

        # Insert default roles
        for name, description in DEFAULT_ROLES.items():

            existing_role = connection.execute(
                select(roles.c.id).where(
                    roles.c.name == name
                )
            ).scalar_one_or_none()

            if existing_role is None:

                connection.execute(
                    roles.insert().values(
                        name=name,
                        description=description
                    )
                )

                print(f"Role created: {name}")


        # Insert default permissions
        for name, description in DEFAULT_PERMISSIONS.items():

            existing_permission = connection.execute(
                select(permissions.c.id).where(
                    permissions.c.name == name
                )
            ).scalar_one_or_none()

            if existing_permission is None:

                connection.execute(
                    permissions.insert().values(
                        name=name,
                        description=description
                    )
                )

                print(f"Permission created: {name}")


        # Assign permissions to roles
        for role_name, permission_names in ROLE_PERMISSIONS.items():

            role_id = connection.execute(
                select(roles.c.id).where(
                    roles.c.name == role_name
                )
            ).scalar_one()

            for permission_name in permission_names:

                permission_id = connection.execute(
                    select(permissions.c.id).where(
                        permissions.c.name == permission_name
                    )
                ).scalar_one()

                existing_mapping = connection.execute(
                    select(role_permissions.c.role_id).where(
                        role_permissions.c.role_id == role_id,
                        role_permissions.c.permission_id == permission_id
                    )
                ).first()

                if existing_mapping is None:

                    connection.execute(
                        role_permissions.insert().values(
                            role_id=role_id,
                            permission_id=permission_id
                        )
                    )

    print("Default roles and permissions configured successfully")


if __name__ == "__main__":
    seed_database()