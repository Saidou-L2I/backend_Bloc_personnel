from flask_jwt_extended import get_jwt_identity

def get_current_user_id():
    """Récupère l'ID utilisateur du JWT et le convertit en int.

    Défend contre les cas où le jeton ne contient pas d'identité ou
    si celle-ci ne peut pas être transformée en entier, afin de renvoyer
    un message d'erreur clair plutôt qu'une 500 interne silencieuse.
    """
    identity = get_jwt_identity()
    if identity is None:
        # normalement `@jwt_required()` empêche cela, mais on ajoute une garde
        raise RuntimeError('Identité JWT manquante')
    try:
        return int(identity)
    except (ValueError, TypeError) as e:
        raise RuntimeError(f'Identité JWT invalide : {identity!r}') from e