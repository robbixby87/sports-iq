import io
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title='Sports IQ | NFL & UFC', page_icon='🏈', layout='wide')
ROOT = Path(__file__).parent
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
NFL_BASE = 'https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{year}.csv'
UFC_BASE = 'https://raw.githubusercontent.com/larissapavan/ufc-historical-fight-dataset/main/{name}.csv'

@st.cache_data(show_spinner=False)
def read_csv(path, modified):
    return pd.read_csv(path, low_memory=False)

def get_frame(path):
    return read_csv(str(path), path.stat().st_mtime)

def download(url, destination):
    response = requests.get(url, timeout=90, headers={'User-Agent': 'SportsIQ-Research/1.0'})
    response.raise_for_status()
    frame = pd.read_csv(io.BytesIO(response.content), low_memory=False)
    if frame.empty:
        raise ValueError('Downloaded file is empty')
    frame.to_csv(destination, index=False)
    return len(frame)

def sync():
    success, errors = [], []
    for year in range(2021, datetime.now().year + 1):
        filename = f'nfl_week_{year}.csv'
        try:
            rows = download(NFL_BASE.format(year=year), DATA / filename)
            success.append(f'{filename}: {rows:,} rows')
        except Exception as e:
            errors.append(f'{filename}: {e}')
    for name in ('fighters', 'fights', 'events'):
        filename = f'ufc_{name}.csv'
        try:
            rows = download(UFC_BASE.format(name=name), DATA / filename)
            success.append(f'{filename}: {rows:,} rows')
        except Exception as e:
            errors.append(f'{filename}: {e}')
    read_csv.clear()
    return success, errors

st.title('🏈 Sports IQ  ·  NFL + UFC')
st.caption('Historical athlete performance explorer • Not a betting or wagering tool')
with st.sidebar:
    st.header('Data management')
    if st.button('⬇️ Download / refresh all data', type='primary', use_container_width=True):
        with st.spinner('Downloading published CSV datasets…'):
            ok, bad = sync()
        if ok:
            st.success(f'Imported {len(ok)} files')
            with st.expander('Imported files'):
                st.write('\n'.join(ok))
        if bad:
            st.warning('Some files could not be downloaded; other files remain available.')
            with st.expander('Download errors'):
                st.write('\n'.join(bad))
    files = sorted(DATA.glob('*.csv'))
    st.metric('Local CSV files', len(files))
    if files:
        st.caption('Last file updated: ' + datetime.fromtimestamp(max(f.stat().st_mtime for f in files)).strftime('%Y-%m-%d %H:%M'))
    st.markdown('[NFL source](https://github.com/nflverse/nflverse-data/releases/tag/stats_player)  ·  [UFC source](https://github.com/larissapavan/ufc-historical-fight-dataset)')

nfl_tab, ufc_tab, data_tab = st.tabs(['🏈 NFL players', '🥊 UFC fighters', '🗂️ Data library'])
with nfl_tab:
    paths = sorted(DATA.glob('nfl_week_*.csv'))
    if not paths:
        st.info('Click **Download / refresh all data** in the sidebar to get NFL statistics.')
    else:
        nfl = pd.concat((get_frame(p) for p in paths), ignore_index=True)
        nfl.columns = nfl.columns.str.strip()
        name_col = next((c for c in ['player_display_name','player_name','player'] if c in nfl.columns), None)
        if not name_col:
            st.error('The NFL source schema changed: no player name column found.')
        else:
            names = sorted(nfl[name_col].dropna().astype(str).unique())
            query = st.text_input('Find an NFL player', placeholder='Search by name…')
            matches = [n for n in names if query.casefold() in n.casefold()]
            if not matches:
                st.warning('No matching player found.')
            else:
                athlete = st.selectbox('Player', matches)
                player = nfl[nfl[name_col].astype(str) == athlete].copy()
                metric_options = {label: col for label,col in {
                    'Passing yards':'passing_yards', 'Rushing yards':'rushing_yards',
                    'Receiving yards':'receiving_yards', 'Receptions':'receptions',
                    'Passing TDs':'passing_tds', 'Rushing TDs':'rushing_tds',
                    'Receiving TDs':'receiving_tds', 'Targets':'targets'
                }.items() if col in player.columns}
                if not metric_options:
                    st.warning('No supported NFL statistics found in the downloaded file.')
                else:
                    label = st.selectbox('Statistic', list(metric_options))
                    metric = metric_options[label]
                    player[metric] = pd.to_numeric(player[metric], errors='coerce')
                    player = player.dropna(subset=[metric])
                    sort_cols = [c for c in ('season','week') if c in player.columns]
                    if sort_cols:
                        player = player.sort_values(sort_cols)
                    if 'season_type' in player.columns:
                        player = player[player['season_type'].astype(str).str.upper().isin(['REG','REGULAR'])]
                    player = player.tail(100)
                    a,b,c = st.columns(3)
                    a.metric('Games',len(player))
                    b.metric('Average per game', f'{player[metric].mean():.1f}' if len(player) else '—')
                    c.metric('Last 5-game average',f'{player[metric].tail(5).mean():.1f}' if len(player) else '—')
                    if len(player):
                        player['Game'] = range(1,len(player)+1)
                        fig = px.line(player, x='Game',y=metric,markers=True,title=f'{athlete} — {label} by game')
                        st.plotly_chart(fig,use_container_width=True)
                        st.dataframe(player[[c for c in ['season','week','recent_team','opponent_team',metric] if c in player.columns]].iloc[::-1],use_container_width=True,hide_index=True)
with ufc_tab:
    path = DATA / 'ufc_fights.csv'
    if not path.exists():
        st.info('Click **Download / refresh all data** in the sidebar to get UFC statistics.')
    else:
        fights = get_frame(path)
        st.caption(f'{len(fights):,} historical fight records loaded')
        st.write('Available UFC columns:', ', '.join(fights.columns))
        candidate_cols = [c for c in fights.columns if any(term in c.lower() for term in ('fighter','red','blue','winner'))]
        if candidate_cols:
            search = st.text_input('Find a UFC fighter',placeholder='Type a fighter name…')
            if search:
                mask = pd.Series(False,index=fights.index)
                for col in candidate_cols:
                    mask |= fights[col].astype(str).str.contains(search,case=False,regex=False,na=False)
                selected = fights[mask]
                st.metric('Matching fight records',len(selected))
                st.dataframe(selected.head(200),use_container_width=True,hide_index=True)
                numeric_cols = selected.select_dtypes(include='number').columns.tolist()
                if len(selected)>1 and numeric_cols:
                    stat = st.selectbox('Explore a recorded UFC statistic',numeric_cols)
                    st.plotly_chart(px.histogram(selected,x=stat,title=f'Distribution of {stat}'),use_container_width=True)
            else:
                st.dataframe(fights.head(15),use_container_width=True,hide_index=True)
        else:
            st.warning('UFC columns are not recognized; inspect the Data library for available fields.')
with data_tab:
    files = sorted(DATA.glob('*.csv'))
    if not files:
        st.info('No files yet. Use the download button in the sidebar.')
    else:
        chosen = st.selectbox('Dataset',files,format_func=lambda p:p.name)
        frame = get_frame(chosen)
        st.write(f'**{len(frame):,} rows** · **{len(frame.columns)} columns**')
        st.dataframe(frame.head(100),use_container_width=True,hide_index=True)
        st.download_button('Download this CSV',chosen.read_bytes(),file_name=chosen.name,mime='text/csv')
