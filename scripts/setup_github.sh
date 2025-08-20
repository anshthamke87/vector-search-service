#!/bin/bash
# GitHub Repository Setup Script
# Run this script with your GitHub token as argument

set -e

if [ -z "$1" ]; then
    echo "❌ Usage: $0 <github_token>"
    echo "Get your token from: https://github.com/settings/tokens"
    exit 1
fi

GITHUB_TOKEN="$1"
GITHUB_USERNAME="anshthamke87"
REPO_NAME="vector-search-service"

echo "🚀 Setting up GitHub repository..."

# Create repository using GitHub API
echo "📝 Creating repository on GitHub..."
curl -H "Authorization: token $GITHUB_TOKEN" \
     -H "Accept: application/vnd.github.v3+json" \
     https://api.github.com/user/repos \
     -d '{
       "name": "'$REPO_NAME'",
       "description": "Production-ready semantic search service with FAISS, Sentence Transformers, and FastAPI",
       "homepage": "https://github.com/'$GITHUB_USERNAME'/'$REPO_NAME'",
       "private": false,
       "has_issues": true,
       "has_projects": true,
       "has_wiki": true
     }'

echo ""
echo "✅ Repository created successfully!"
echo "🔗 Repository URL: https://github.com/$GITHUB_USERNAME/$REPO_NAME"

# Setup local git and push
echo "🔧 Setting up local git repository..."
python -c "
from documentation_and_git_setup import setup_git_repository
success = setup_git_repository('$GITHUB_TOKEN')
exit(0 if success else 1)
"

if [ $? -eq 0 ]; then
    echo "✅ Git setup completed successfully!"
    echo ""
    echo "🎯 Next steps:"
    echo "1. Visit: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo "2. Add repository description and topics"
    echo "3. Enable GitHub Pages (optional)"
    echo "4. Setup CI/CD (optional)"
    echo ""
    echo "🚀 Your vector search service is now on GitHub!"
else
    echo "❌ Git setup failed"
    exit 1
fi
