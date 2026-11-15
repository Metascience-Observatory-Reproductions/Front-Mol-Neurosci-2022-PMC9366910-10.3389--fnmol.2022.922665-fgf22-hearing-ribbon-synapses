% Regenerate values of the supplementary spreadsheets Table_1.XLSX (ABR wave I amplitude and latency sheets) and
% Table_3.XLSX (qPCR sheet) of Hou et al., "FGF22 deletion causes hidden hearing loss by affecting the function of
% inner hair cell ribbon synapses", Frontiers in Molecular Neuroscience 15:922665 (2022),
% https://doi.org/10.3389/fnmol.2022.922665, from MATLAB's default random stream.  Runs in MATLAB and in GNU Octave.
%
% z = randn(N, 1) after rng('default') is read in order.  Each column (24 samples in Table_1, 12 in Table_3) is a
% window of consecutive draws, printed as the four-decimal floor of a + b*z (a negative draw: of |a + b*z|).  The
% windows are the same as in replay.py (stream positions are 0-based there, 1-based here).
%
% MATLAB: rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there the same
% Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 21317;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% sheet, column, first sample row, samples, offset of the first sample (0-based), a, b
B = {
  'AMP wave 16K', 'O', 6, 24, 12821, 1.8, 0.8;
  'AMP wave 16K', 'P', 6, 24, 12845, 1.8, 0.8;
  'AMP wave 16K', 'Q', 6, 24, 13325, 1.4, 0.9;
  'AMP wave 16K', 'R', 6, 24, 13277, 1.4, 0.9;
  'AMP wave 16K', 'S', 6, 24, 13301, 1.4, 0.9;
  'AMP wave 16K', 'T', 6, 24, 13325, 1.4, 0.9;
  'AMP wave 16K', 'U', 6, 24, 13877, 1.1, 0.9;
  'AMP wave 16K', 'V', 6, 24, 13853, 1.1, 0.9;
  'AMP wave 16K', 'W', 6, 24, 14405, 1.0, 0.5;
  'AMP wave 16K', 'X', 6, 24, 14429, 1.0, 0.5;
  'AMP wave 8K', 'D', 6, 24, 2189, 5.37026, 0.63532;
  'AMP wave 8K', 'G', 6, 24, 1517, 1.3423, 1.01153;
  'AMP wave 8K', 'H', 6, 24, 2141, 3.17, 0.58;
  'AMP wave 8K', 'I', 6, 24, 1157, 1.47, 0.5;
  'AMP wave 8K', 'J', 6, 24, 629, 2.24, 0.92;
  'AMP wave 8K', 'K', 6, 24, 293, 2.0, 0.44;
  'AMP wave 8K', 'L', 6, 24, 269, 2.0, 0.44;
  'AMP wave 8K', 'M', 6, 24, 1901, 1.7, 0.44;
  'AMP wave 8K', 'N', 6, 24, 1925, 1.7, 0.44;
  'AMP wave 8K', 'O', 6, 24, 1781, 1.69999, 0.43998;
  'AMP wave 8K', 'P', 6, 24, 1757, 1.70001, 0.43999;
  'AMP wave 8K', 'Q', 6, 24, 1493, 1.0, 0.23;
  'AMP wave 8K', 'R', 6, 24, 1157, 1.0, 0.23;
  'AMP wave 8K', 'S', 6, 24, 1541, 1.0, 0.23;
  'AMP wave 8K', 'T', 6, 24, 1373, 1.0, 0.23;
  'Latency wave 16K', 'C', 6, 24, 173, 1.6, 0.5;
  'Latency wave 16K', 'D', 6, 24, 197, 1.6, 0.5;
  'Latency wave 16K', 'E', 6, 24, 19661, 1.6, 0.4;
  'Latency wave 16K', 'F', 6, 24, 19685, 1.6, 0.4;
  'Latency wave 16K', 'G', 6, 24, 20285, 1.7, 0.4;
  'Latency wave 16K', 'H', 6, 24, 20261, 1.7, 0.4;
  'Latency wave 16K', 'I', 6, 24, 20621, 1.7, 0.4;
  'Latency wave 16K', 'J', 6, 24, 20477, 1.7, 0.4;
  'Latency wave 16K', 'K', 6, 24, 20693, 1.7, 0.4;
  'Latency wave 16K', 'L', 6, 24, 20549, 1.7, 0.4;
  'Latency wave 16K', 'M', 6, 24, 20669, 1.7, 0.4;
  'Latency wave 16K', 'N', 6, 24, 20405, 1.7, 0.4;
  'Latency wave 16K', 'O', 6, 24, 20909, 1.9, 0.4;
  'Latency wave 16K', 'P', 6, 24, 20741, 1.9, 0.4;
  'Latency wave 16K', 'Q', 6, 24, 20765, 1.9, 0.4;
  'Latency wave 16K', 'R', 6, 24, 21029, 1.9, 0.4;
  'Latency wave 16K', 'S', 6, 24, 20957, 1.9, 0.4;
  'Latency wave 16K', 'T', 6, 24, 21293, 1.9, 0.4;
  'Latency wave 16K', 'U', 6, 24, 21197, 1.9, 0.4;
  'Latency wave 16K', 'V', 6, 24, 20837, 1.9, 0.4;
  'Latency wave 16K', 'W', 6, 24, 21173, 1.9, 0.4;
  'Latency wave 16K', 'X', 6, 24, 21245, 1.9, 0.4;
  'Latency wave 8K', 'C', 6, 24, 15557, 1.83, 0.8;
  'Latency wave 8K', 'D', 6, 24, 15581, 1.83, 0.8;
  'Latency wave 8K', 'E', 6, 24, 16181, 1.9, 0.8;
  'Latency wave 8K', 'F', 6, 24, 16205, 1.9, 0.8;
  'Latency wave 8K', 'G', 6, 24, 16925, 2.0, 0.5;
  'Latency wave 8K', 'H', 6, 24, 16949, 2.0, 0.5;
  'Latency wave 8K', 'I', 6, 24, 17741, 2.1, 0.2;
  'Latency wave 8K', 'J', 6, 24, 17765, 2.1, 0.2;
  'Latency wave 8K', 'K', 6, 24, 18269, 2.2, 0.3;
  'Latency wave 8K', 'L', 6, 24, 18293, 2.2, 0.3;
  'Latency wave 8K', 'M', 6, 24, 17885, 2.2, 0.3;
  'Latency wave 8K', 'N', 6, 24, 17909, 2.2, 0.3;
  'Latency wave 8K', 'O', 6, 24, 18533, 2.3, 0.4;
  'Latency wave 8K', 'P', 6, 24, 18509, 2.3, 0.4;
  'Latency wave 8K', 'Q', 6, 24, 18821, 2.3, 0.4;
  'Latency wave 8K', 'R', 6, 24, 18845, 2.3, 0.4;
  'Latency wave 8K', 'S', 6, 24, 18797, 2.3, 0.4;
  'Latency wave 8K', 'U', 6, 24, 19469, 2.4, 0.4;
  'Latency wave 8K', 'V', 6, 24, 18461, 2.3, 0.4;
  'Latency wave 8K', 'W', 6, 24, 19493, 2.4, 0.4;
  'Latency wave 8K', 'X', 6, 24, 18989, 2.3, 0.4;
  'PCR结果', 'C', 3, 12, 329, 3.35843, 0.31692;
  'PCR结果', 'F', 3, 12, 1289, 4.5576, 0.3706;
  'PCR结果', 'G', 3, 12, 1361, 3.30748, 0.3067;
};
expected = {'AMP wave 16K|Q12', 'AMP wave 16K|Q16', 'AMP wave 16K|Q19', 'AMP wave 16K|S26', ...
  'AMP wave 16K|S27', 'AMP wave 16K|S28', 'AMP wave 16K|T28', 'AMP wave 16K|U12', ...
  'AMP wave 16K|U16', 'AMP wave 16K|U28', 'AMP wave 16K|U6', 'AMP wave 16K|W24', ...
  'AMP wave 16K|W29', 'AMP wave 16K|W9', 'AMP wave 8K|D11', 'AMP wave 8K|G10', ...
  'AMP wave 8K|G29', 'AMP wave 8K|H23', 'AMP wave 8K|H29', 'AMP wave 8K|J13', ...
  'AMP wave 8K|J16', 'AMP wave 8K|J18', 'AMP wave 8K|J24', 'AMP wave 8K|K16', ...
  'AMP wave 8K|L22', 'AMP wave 8K|M15', 'AMP wave 8K|M20', 'AMP wave 8K|M6', ...
  'AMP wave 8K|M8', 'AMP wave 8K|O19', 'AMP wave 8K|O24', 'AMP wave 8K|O27', ...
  'AMP wave 8K|O9', 'AMP wave 8K|P13', 'AMP wave 8K|P15', 'AMP wave 8K|P18', ...
  'AMP wave 8K|P28', 'AMP wave 8K|Q23', 'AMP wave 8K|Q28', 'AMP wave 8K|Q9', ...
  'AMP wave 8K|R25', 'AMP wave 8K|R27', 'AMP wave 8K|R6', 'Latency wave 16K|E22', ...
  'Latency wave 16K|E25', 'Latency wave 16K|F12', 'Latency wave 16K|F13', 'Latency wave 16K|F29', ...
  'Latency wave 16K|N28', 'Latency wave 8K|C11', 'Latency wave 8K|C14', 'Latency wave 8K|D29', ...
  'Latency wave 8K|I18', 'Latency wave 8K|I26', 'Latency wave 8K|J26', 'Latency wave 8K|J27', ...
  'Latency wave 8K|J28', 'Latency wave 8K|M20', 'PCR结果|F3', 'PCR结果|F4', ...
  'PCR结果|F5'};

% published values: sheet|cell -> number (kind 'sample' of published_values.csv)
fid = fopen('published_values.csv'); fgetl(fid);
pub = containers.Map();
while true
  ln = fgetl(fid);
  if ~ischar(ln), break; end
  p = strsplit(ln, ',', 'CollapseDelimiters', false);
  if strcmp(p{7}, 'sample') && ~strcmp(p{2}, 'ABR') && ~strcmp(p{2}, 'Sheet1')
    pub([p{2} '|' p{3}]) = str2double(p{8});
  end
end
fclose(fid);

ngood = 0; nabs = 0; bad = {};
for r = 1:size(B, 1)
  sheet = B{r, 1}; col = B{r, 2}; r0 = B{r, 3}; n = B{r, 4}; start = B{r, 5};
  a = B{r, 6}; b = B{r, 7};
  for i = 0:n-1
    key = [sheet '|' col num2str(r0 + i)];
    if ~isKey(pub, key), continue; end
    g = a + b * z(start + i + 1);
    if abs(floor(g * 1e4 + 1e-7) / 1e4 - pub(key)) < 1e-9
      ngood = ngood + 1;
    elseif g < 0 && abs(floor(abs(g) * 1e4 + 1e-7) / 1e4 - pub(key)) < 1e-9
      ngood = ngood + 1; nabs = nabs + 1;
    else
      bad{end + 1} = key;
    end
  end
end
if ~isequal(sort(bad), sort(expected))
  error('unexpected set of cells that do not reproduce');
end
printf('%d cells inside the windows do not reproduce (listed in not_reproduced.csv)\n', numel(bad));
printf('%d of %d claimed cells reproduced exactly at their printed precision\n', ngood, ngood);
