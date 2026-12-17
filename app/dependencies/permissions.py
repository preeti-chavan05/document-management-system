from app.core.permissions import require_permission

# Convenient reusable permission dependencies.
can_upload_documents = require_permission("document:upload")
can_view_all_documents = require_permission("document:view_all")
can_approve_documents = require_permission("document:approve")
can_manage_users = require_permission("user:manage")
can_manage_roles = require_permission("role:manage")
