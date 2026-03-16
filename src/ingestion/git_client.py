import os
import git
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class GitFileChange:
    file_path: str
    change_type: str  # 'A' for added, 'M' for modified, 'D' for deleted
    
class GitClient:
    def __init__(self, clone_dir: str):
        self.clone_dir = clone_dir
        os.makedirs(self.clone_dir, exist_ok=True)
        
    def clone_or_pull(self, repo_url: str) -> git.Repo:
        repo_name = repo_url.split('/')[-1].replace('.git', '')
        repo_path = os.path.join(self.clone_dir, repo_name)
        
        if os.path.exists(os.path.join(repo_path, '.git')):
            print(f"Pulling latest changes for {repo_name}...")
            repo = git.Repo(repo_path)
            origin = repo.remotes.origin
            origin.pull()
        else:
            print(f"Cloning {repo_url} into {repo_path}...")
            repo = git.Repo.clone_from(repo_url, repo_path)
            
        return repo
    
    def get_changed_files(self, repo: git.Repo, old_commit: str, new_commit: str = 'HEAD') -> List[GitFileChange]:
        changes = []
        diffs = repo.commit(old_commit).diff(new_commit)
        
        for diff in diffs:
            # diff.a_path or b_path might be None depending on change type
            path = diff.a_path if diff.a_path else diff.b_path
            if not path or not path.endswith('.cs') or path.endswith('Designer.cs'):
                continue
            
            change_type = 'M'
            if diff.new_file:
                change_type = 'A'
            elif diff.deleted_file:
                change_type = 'D'
                
            changes.append(GitFileChange(
                file_path=diff.a_path if diff.a_path else diff.b_path,
                change_type=change_type
            ))
            
        return changes
