import os
from pydriller import Repository

def analyze_lucene_commits():
    issue_ids = ["LUCENE-12", "LUCENE-17", "LUCENE-701", "LUCENE-1200", "LUCENE-1799"]
    repo_url = "https://github.com/apache/lucene"

    unique_commits = set()
    total_unique_files = 0
    total_dmm_score = 0.0

    print("Checking repository commits... This might take some time depending on repository size.")
    
    # Traverse commits
    repo = Repository(repo_url)
    for commit in repo.traverse_commits():
        # Process only if the commit msg contains any required issue Id
        if any(issue_id in commit.msg for issue_id in issue_ids):
            if commit.hash not in unique_commits:
                unique_commits.add(commit.hash)
                
                # Track unique files modified in this specific commit
                files_changed = set()
                
                # Check modified files
                for modified_file in commit.modified_files:
                    # Consider only ADD, MODIFY, and DELETE
                    if modified_file.change_type.name in ['ADD', 'MODIFY', 'DELETE']:
                        # Use new_path if available; otherwise fallback to old_path
                        path = modified_file.new_path if modified_file.new_path is not None else modified_file.old_path
                        if path:
                            files_changed.add(path)
                
                # Add unique files modified in this commit to the total counter
                total_unique_files += len(files_changed)

                # DMM metrics (Delta Maintainability Model)
                # DMM metrics can be None if they are not determinable (e.g., config files)
                dmm_size = commit.dmm_unit_size if commit.dmm_unit_size is not None else 0.0
                dmm_complexity = commit.dmm_unit_complexity if commit.dmm_unit_complexity is not None else 0.0
                dmm_interfacing = commit.dmm_unit_interfacing if commit.dmm_unit_interfacing is not None else 0.0
                
                total_dmm_score += (dmm_size + dmm_complexity + dmm_interfacing)

    total_commits = len(unique_commits)
    
    if total_commits > 0:
        avg_files = total_unique_files / total_commits
        avg_dmm = total_dmm_score / total_commits
    else:
        avg_files = 0.0
        avg_dmm = 0.0

    print(f"Total commits analysez.. {total_commits}")
    print(f"Average number of files chabged.. {avg_files:.2f}")
    print(f"average dmm metrics... {avg_dmm:.2f}")

if __name__ == "__main__":
    analyze_lucene_commits()
