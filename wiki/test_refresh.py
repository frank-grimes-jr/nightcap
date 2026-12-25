"""Real Git regressions: new source and uncommitted work must trigger wiki review."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from check_refresh import changed_sources, git


class RefreshTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        git(self.repo, 'init', '-q')
        (self.repo/'server-mods').mkdir()
        (self.repo/'server-mods/rule.txt').write_text('original\n')
        self.commit()
        self.review = {'reviewed_revision':git(self.repo, 'rev-parse', 'HEAD'),
                       'source_paths':['server-mods/', 'docs/releases/']}

    def commit(self):
        git(self.repo, 'add', '.')
        git(self.repo, '-c', 'user.name=Wiki test', '-c', 'user.email=wiki@example.invalid', 'commit', '-qm', 'fixture')

    def test_new_system_and_deleted_source_require_review(self):
        (self.repo/'server-mods/rule.txt').unlink()
        (self.repo/'server-mods/new-feature.txt').write_text('new\n')
        self.commit()
        self.assertEqual(changed_sources(self.repo,self.review,'HEAD'),
                         ['server-mods/new-feature.txt','server-mods/rule.txt'])

    def test_working_tree_tracks_staged_unstaged_and_untracked(self):
        (self.repo/'server-mods/rule.txt').write_text('changed\n')
        git(self.repo,'add','server-mods/rule.txt')
        (self.repo/'server-mods/rule.txt').write_text('changed again\n')
        (self.repo/'server-mods/untracked.txt').write_text('new\n')
        self.assertEqual(changed_sources(self.repo,self.review,'HEAD'),[])
        self.assertEqual(changed_sources(self.repo,self.review,'HEAD',True),
                         ['server-mods/rule.txt','server-mods/untracked.txt'])

    def test_unrelated_files_do_not_require_content_review(self):
        (self.repo/'README.md').write_text('local setup\n')
        self.commit()
        self.assertEqual(changed_sources(self.repo,self.review,'HEAD'),[])

    def test_staged_change_canceled_only_in_working_copy_still_requires_review(self):
        path = self.repo/'server-mods/rule.txt'
        path.write_text('staged change\n')
        git(self.repo,'add','server-mods/rule.txt')
        path.write_text('original\n')
        self.assertEqual(changed_sources(self.repo,self.review,'HEAD',True),['server-mods/rule.txt'])

    def test_separate_game_and_wiki_branches_are_both_checked(self):
        path=self.repo/'server-mods/rule.txt'
        path.write_text('game')
        self.commit()
        game=git(self.repo,'rev-parse','HEAD')
        git(self.repo,'switch','-q','-c','wiki',self.review['reviewed_revision'])
        path.write_text('wiki')
        self.commit()
        review=dict(self.review,reviewed_revision=game,reviewed_wiki_revision=git(self.repo,'rev-parse','HEAD'))
        self.assertEqual(changed_sources(self.repo,review,game,True),[])
        self.assertEqual(changed_sources(self.repo,review,'HEAD',True),[])
        path.write_text('unreviewed')
        self.commit()
        path.write_text('wiki')
        git(self.repo,'add','.')
        self.assertEqual(changed_sources(self.repo,review,game,True),['server-mods/rule.txt'])
        self.assertEqual(changed_sources(self.repo,review,'HEAD'),['server-mods/rule.txt'])
        git(self.repo,'restore','--staged','--','server-mods/rule.txt')
        path.write_text('unreviewed')
        git(self.repo,'switch','-q','-c','game',game)
        path.write_text('new game change')
        self.commit()
        self.assertEqual(changed_sources(self.repo,review,'HEAD'),['server-mods/rule.txt'])

    def test_missing_revision_cannot_pass(self):
        with self.assertRaises(subprocess.CalledProcessError):
            changed_sources(self.repo,self.review,'missing-reference')


if __name__ == '__main__':
    unittest.main()
