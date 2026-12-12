"""Public profile data. Ordinary builds use a small, reproducible offline snapshot."""
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

USER = 'NamithRN'
SNAPSHOT = Path(__file__).with_name('activity.json')
QUERY = '''
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(privacy: PUBLIC, includeUserRepositories: true) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name stargazerCount forkCount pushedAt createdAt
        languages(first: 30, orderBy: {field: SIZE, direction: DESC}) { nodes { name color } }
      }
    }
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
'''


def fetch():
    result = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={QUERY}', '-f', f'login={USER}'],
                            stdout=subprocess.PIPE, check=True)
    user = json.loads(result.stdout)['data']['user']
    projects = user['repositories']
    if len(projects['nodes']) != projects['totalCount']:
        raise ValueError('Incomplete repository list; paginate before refreshing.')

    # GitHub pads the calendar to week boundaries. Keep exactly 365 days,
    # recording just the active dates; a missing tile has zero contributions.
    calendar = user['contributionsCollection']['contributionCalendar']
    days = [d for w in calendar['weeks'] for d in w['contributionDays']][-365:]
    end = date.fromisoformat(days[-1]['date'])
    if len(days) != 365 or date.fromisoformat(days[0]['date']) != end - timedelta(days=364):
        raise ValueError('Incomplete contribution year')

    repos, colors = {}, {}
    for repo in sorted(projects['nodes'], key=lambda r: r['name']):
        languages = repo['languages']['nodes']
        colors.update({lang['name']: lang['color'] or '#eaffea' for lang in languages})
        repos[repo['name']] = {
            'stars': repo['stargazerCount'], 'forks': repo['forkCount'],
            'pushed': (repo['pushedAt'] or repo['createdAt'])[:10],
            'languages': [lang['name'] for lang in languages],
        }
    return {
        'since': user['createdAt'][:10], 'through': end.isoformat(),
        'contributions': {d['date']: d['contributionCount'] for d in days if d['contributionCount']},
        'followers': user['followers']['totalCount'], 'pulls': user['pullRequests']['totalCount'],
        'issues': user['issues']['totalCount'], 'guilds': user['repositoriesContributedTo']['totalCount'],
        'colors': colors, 'repos': repos,
    }


MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def short_date(day):
    return f'{MONTHS[day.month - 1]} {day.day}'
