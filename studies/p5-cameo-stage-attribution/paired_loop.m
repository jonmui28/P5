function [al_results] = paired_loop(experiment, C, T, observe, budget, trace_enabled, prefix_count)

% This software was developed by employees of the National Institute of
% Standards and Technology (NIST), an agency of the Federal Government and
% is being made available as a public service. Pursuant to title 17 United
% States Code Section 105, works of NIST employees are not subject to
% copyright protection in the United States.  This software may be subject
% to foreign copyright.  Permission in the United States and in foreign
% countries, to the extent that NIST may hold copyright, to use, copy,
% modify, create derivative works, and distribute this software and its
% documentation without fee is hereby granted on a non-exclusive basis,
% provided that this notice and disclaimer of warranty appears in all
% copies.

% THE SOFTWARE IS PROVIDED 'AS IS' WITHOUT ANY WARRANTY OF ANY KIND, EITHER
% EXPRESSED, IMPLIED, OR STATUTORY, INCLUDING, BUT NOT LIMITED TO, ANY
% WARRANTY THAT THE SOFTWARE WILL CONFORM TO SPECIFICATIONS, ANY IMPLIED
% WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND
% FREEDOM FROM INFRINGEMENT, AND ANY WARRANTY THAT THE DOCUMENTATION WILL
% CONFORM TO THE SOFTWARE, OR ANY WARRANTY THAT THE SOFTWARE WILL BE ERROR
% FREE.  IN NO EVENT SHALL NIST BE LIABLE FOR ANY DAMAGES, INCLUDING, BUT
% NOT LIMITED TO, DIRECT, INDIRECT, SPECIAL OR CONSEQUENTIAL DAMAGES,
% ARISING OUT OF, RESULTING FROM, OR IN ANY WAY CONNECTED WITH THIS
% SOFTWARE, WHETHER OR NOT BASED UPON WARRANTY, CONTRACT, TORT, OR
% OTHERWISE, WHETHER OR NOT INJURY WAS SUSTAINED BY PERSONS OR PROPERTY OR
% OTHERWISE, AND WHETHER OR NOT LOSS WAS SUSTAINED FROM, OR AROSE OUT OF
% THE RESULTS OF, OR USE OF, THE SOFTWARE OR SERVICES PROVIDED HEREUNDER.

% A. Gilad Kusne, NIST, aaron.kusne@nist.gov, Release 8/01/2020
% If using this work for a publication, please cite:
% Kusne, A. Gilad, et al. "On-the-fly closed-loop materials discovery
% via Bayesian active learning." Nature communications 11.1 (2020): 1-11.

% load the appropriate data if simulation or real experiment.
XY = tern2cart(C(:,[2 3 1])*100);
experiment.point_position_to_index = [(1:size(XY,1))' XY]; %
experiment.performance.fmiw = [];
Cexp_XY = tern2cart(C);

% Select initial points to measure
coarse_indices = experiment.coarse_indices(:);

% initial measurements
[Xa, Fa] = read_observations(observe, coarse_indices, numel(T));

% composition data to graph
S = form_graph_171116a(C, XY, experiment);
S = use_prior_to_impact_S(experiment, S);

measured_indices_just_experimental = coarse_indices';
num_new = length(measured_indices_just_experimental);
N_unmeasured = size(XY,1) - num_new;

Sa = S(measured_indices_just_experimental,measured_indices_just_experimental);
Ra = C(measured_indices_just_experimental,:);
R = C;

jj = 1;
risk_ = []; cluster_path = []; query_path = []; certainty_path = {};

% while unmeasured samples still exist
fprintf('Number to measure: %d', N_unmeasured);
BO_lambda = .1;
cluster_similarity_matrix = NaN( size(XY,1), size(XY,1));
query_in_sequence = coarse_indices(:)';
query_BO_bool = false;
query_UCB_list = [];
query_AL_list = [];
for ii = 1:length(coarse_indices)
    query_list(ii).value = coarse_indices(ii);
    query_list(ii).type = 'initial';
end
AL_number_of_iterations = 0;
BO_number_of_iterations = 1;
fmiw_ = [];
Nl = 0;
trace = cell(budget - numel(coarse_indices), 1);
trace_count = 0;

% Active learning sequential sampling
while N_unmeasured > 0 && numel(measured_indices_just_experimental) < budget
    if trace_enabled
        choice_state = struct('rng', rng, 'history', query_in_sequence, 'maps', cluster_path, ...
            'switched', query_BO_bool, 'bo_iteration', BO_number_of_iterations);
    end
    experiment.measured_indices_just_experimental = measured_indices_just_experimental;
    AL_number_of_iterations = AL_number_of_iterations + 1;
    brk_str = '\b\b\b';
    brk_length = length( num2str( N_unmeasured + 1) );
    fprintf([brk_str(1:brk_length*2) '%d'], N_unmeasured);
    
    % --------------- CLUSTERING --------------------------
    % Learn phase diagram
    % E218. Only permute the acquired scans viewed by this fit.
    % Xa always stores the original measured rows in ascending paid-site order.
    donor_ids = measured_indices_just_experimental(:)';
    if numel(donor_ids) >= prefix_count
        [donor_ids, donor_rows] = local_donors(Ra, donor_ids);
        fit_scans = Xa(donor_rows,:);
    else
        fit_scans = Xa;
    end
    [Ua, ~, ~, cluster_labels] = phase_diagram_model_AL_160718a(fit_scans, Ra, Sa, T, experiment);
    
    % ---------- PHASE REGION LABEL PROPAGATION ---------------
    [query, certainty, risk, full_cluster_labels] = active_learning_for_phase_diagram_160718b(S, XY, R, measured_indices_just_experimental, Ua, cluster_labels);
    query = query-Nl;
    phase_query = query;
    phase_region = NaN;
    full_cluster_labels = split_cluster_graph(S, full_cluster_labels, R);
    
    cluster_path = [cluster_path; full_cluster_labels'];

    
    % ------------ IDENTIFY IF AL TO BO SWITCH SHOULD HAPPEN -------------
    % if we eventually want BO: Compute cluster similarity to past (and store).
    clusters_to_compare = max(1,AL_number_of_iterations-4):AL_number_of_iterations;
    fmiw = zeros(1,4);
    if AL_number_of_iterations >=5 && experiment.bayesian_optimization
        [clust_perf_mp] = clustering_performance_measures_170930a(full_cluster_labels((Nl+1):end)', cluster_path(end-4:end,(Nl+1):end));
        fmiw = extractfield(clust_perf_mp,'fowlkes_mallows_index')';
        cluster_similarity_matrix( AL_number_of_iterations, clusters_to_compare) = fmiw;
        fmiw_ = [fmiw_; fmiw(end-1)];
        
        % --- Is phase mapping converging?
        if (fmiw(1) >= experiment.phase_mapping_threshold) && (AL_number_of_iterations > 5)
            query_BO_bool = true;
        end
    end    
    
    % E218. Fix treatment timing to the matched intact stopping time.
    % The first property query is made from the already perturbed map.
    assert(numel(measured_indices_just_experimental) >= prefix_count || ~query_BO_bool, ...
        'E218:EarlySwitch','Unexpected switch before the fixed intact prefix.');
    query_BO_bool = numel(measured_indices_just_experimental) >= prefix_count;

    % ------------ SAMPLING -------------------
    % We enter this section with query for active learning, then decide
    % whether to overwrite it with in_sequence, random, or BO.
    
    % for sequential measurements
    unmeasured_sample_list_just_exp = setdiff(1:size(XY,1), measured_indices_just_experimental);% + Nl;
    
    if isempty(unmeasured_sample_list_just_exp)
        break;
    end
    
    BO_alpha_ = [];
    functional_property_estimate = NaN( size(Cexp_XY,1),1);
    functional_property_std = NaN( size(Cexp_XY,1),1);    
    points_of_interest_for_experimental = [];
    if query_BO_bool

        % ---------- DOWN SELECT FOR REGIONS OF INTEREST ------------------------------
        full_cluster_labels_experimental_points = full_cluster_labels( (Nl+1):end);
        unique_labels = unique(full_cluster_labels_experimental_points );
        max_for_each_region = 0*unique_labels;
        
        switch experiment.phase_region_condition
            % --------- COMPUTE GP FOR EACH REGION --------------
            case 'Phase_regions_with_max_by_GP'
                
                % Rather than calculating for all regions, can calculate just for
                % the regions of interest. But then regions of interest must be identified prior.
                [current_cluster_unmeasured_indices_list, current_cluster_measured_indices_list, current_cluster_all_indices_list, current_cluster_all_indices_func_prop_est_list, current_cluster_all_indices_func_prop_std_list] = deal(cell(length(unique_labels),1));
                current_cluster_label_list = cell(length(unique_labels),1);
                label_index = 1;
                for uu = unique_labels'
                    points_in_current_cluster = full_cluster_labels_experimental_points == uu;
                    current_cluster_measured_indices = measured_indices_just_experimental( full_cluster_labels_experimental_points(measured_indices_just_experimental) == uu );

                    current_cluster_unmeasured_indices_list{label_index} = unmeasured_sample_list_just_exp( full_cluster_labels_experimental_points(unmeasured_sample_list_just_exp) == uu );
                    current_cluster_measured_indices_list{label_index} = measured_indices_just_experimental( full_cluster_labels_experimental_points(measured_indices_just_experimental) == uu );
                    current_cluster_label_list{label_index} = uu;
                    current_cluster_all_indices_list{label_index} = find(points_in_current_cluster);
                    
                    if ~isempty(current_cluster_measured_indices)
                        gprMdl = fitrgp(Cexp_XY(current_cluster_measured_indices,:), ...
                            Fa(ismember(measured_indices_just_experimental, current_cluster_measured_indices),:) );
                        [ypred,ystd] = predict(gprMdl,Cexp_XY(points_in_current_cluster,:));
                        functional_property_estimate(points_in_current_cluster) = ypred;
                        functional_property_std(points_in_current_cluster) = ystd;
                        
                        max_for_each_region(label_index) = max(ypred);
                        current_cluster_all_indices_func_prop_est_list{label_index} = ypred;
                        current_cluster_all_indices_func_prop_std_list{label_index} = ystd;
                    end
                    label_index = label_index + 1;
                end
                phase_region_table = table(current_cluster_label_list, max_for_each_region, current_cluster_all_indices_list, current_cluster_all_indices_func_prop_est_list, current_cluster_all_indices_func_prop_std_list, ...
                    current_cluster_measured_indices_list, current_cluster_unmeasured_indices_list);
                phase_region_table.Properties.VariableNames = {'label','max', 'all_idx', 'GPest', 'GPstd', 'measured_idx', 'unmeasured_idx'};
                phase_region_table = sortrows(phase_region_table, 'max', 'descend');
                
        end       
        
        % ---------- select region to investigate -------------
        % ------ this should take into account if more than 1 region to
        % search and no merging -----------
        region_to_investigate = cellfun(@isempty, phase_region_table.unmeasured_idx);
        region_to_investigate = find( ~region_to_investigate);
        region_to_investigate = region_to_investigate(1);
        all_points_of_interest = phase_region_table.all_idx{region_to_investigate};
        phase_region = phase_region_table.label{region_to_investigate};
        unmeasured_points_of_interest = phase_region_table.unmeasured_idx{region_to_investigate};
        
        % --------- COMPUTE UCB SAMPLING CRITERIA --------------
        Dsize = size(XY,1); % Full library size per Eq. 9 of the paper.
        
        % UCB with optional weight to focus on edges
        distance_to_edge = distance_to_edge_of_roi(Cexp_XY, all_points_of_interest, unmeasured_points_of_interest);
        BO_beta = 2*log(Dsize * (BO_number_of_iterations^2) * (pi^2) / (6* BO_lambda) );
        BO_alpha = functional_property_estimate(unmeasured_points_of_interest) ...
            + experiment.BO_exploration*sqrt(BO_beta) * functional_property_std(unmeasured_points_of_interest) ...
            - experiment.BO_edge_weight * distance_to_edge; % This is focus more on edges.
        
        % -------  point selection --------------------        
        [~, alpha_sorted_indices] = sort(BO_alpha, 'descend');
        sorted_unmeasured_points_of_interest = unmeasured_points_of_interest(alpha_sorted_indices);
                       
        query_BO = sorted_unmeasured_points_of_interest(1);
        query = query_BO;
        BO_number_of_iterations = BO_number_of_iterations + 1;
        BO_alpha_ = NaN(1,(size(C,1)-Nl));
        BO_alpha_(unmeasured_points_of_interest) = BO_alpha;
    end
    
    func_est = functional_property_estimate; func_std = functional_property_std;
    if trace_enabled
        trace_count = trace_count + 1;
        trace{trace_count} = struct('state', choice_state, 'query', query, ...
            'phase_query', phase_query, 'partition', full_cluster_labels, 'certainty', certainty, ...
            'risk', risk, 'switch_statistic', fmiw(1), 'property_mode', query_BO_bool, ...
            'phase_region', phase_region, 'property_score', BO_alpha_, 'donors', donor_ids);
    end

    
    % -------------- GETTING DATA FOR QUERY ------------------------
    % Function for measuring a new data point
    % query is only for experimental data (number doesn't include first indices for library entries).
    assert(isnumeric(query) && isreal(query) && isscalar(query) && ...
        query == fix(query) && query >= 1 && query <= size(C,1) && ...
        ~ismember(query,measured_indices_just_experimental), ...
        'CAMEO:InvalidSelection','The author loop proposed an ineligible recipe.');
    query_path = [query_path; query];
    [Xn, Fn] = read_observations(observe, query, numel(T));
    
    
    % -------------- DATA MANAGEMENT ------------------------------
    risk_ = [risk_ risk];
    certainty_path{jj} = certainty;
    F(jj) = jj; 
    jj = jj + 1;
    
    % add uncertain point
    if sum(measured_indices_just_experimental == query)
        '';
    end
    N_unmeasured = N_unmeasured - length(query);
    [measured_indices_just_experimental, sort_index] = sort([measured_indices_just_experimental query]);
    query_in_sequence = [query_in_sequence query];
    Xa = [Xa; Xn];
    Xa = Xa([1:Nl Nl+sort_index], :);
    if experiment.bayesian_optimization
        Fa = [Fa; Fn];
        Fa = Fa(sort_index);
    end
    Ra = R([1:Nl Nl+measured_indices_just_experimental],:);
    Sa = S([1:Nl Nl+measured_indices_just_experimental], [1:Nl Nl+measured_indices_just_experimental]);
    
    if query_BO_bool
        query_UCB_list = [query_UCB_list query];
        query_list_length = length(query_list);
        query_list(query_list_length+1).value = query;
        query_list(query_list_length+1).type = 'UCB';
    else
        query_AL_list = [query_AL_list query];
        query_list_length = length(query_list);
        query_list(query_list_length+1).value = query;
        query_list(query_list_length+1).type = 'AL';        
    end
    
    % The counted campaign above stops at its budget without access to the optimum.
    
    '.';
end

fprintf('\b0\n');

% results to pass
al_results.query_list = query_list;
al_results.cluster_path = cluster_path;
al_results.query_path = query_path;
al_results.certainty_path = certainty_path;
al_results.paid = query_in_sequence;
al_results.trace = trace(1:trace_count);
clearvars -except al_results;
'';

%------------- Use of Prior in S ----------------------
%------------------------------------------------------
function [S] = use_prior_to_impact_S(experiment, S)
if experiment.function_property_prior
    LL = 0;
    % W_boost is 1 if the prior labels are the same, 0 otherwise, except
    % for the diagonal which is 0.
    % Adding this will just boost samples with similar labels, but we also
    % want to subtract from samples with dissimilar labels.
    W_boost = experiment.W_boost;
    W_boost(W_boost == 0) = -1; % if no connection, set 0 -> -1
    W_boost = W_boost .* (~eye(size(W_boost,1))); % Connection =1, no connection = -1, diagonal = 0;
    W_boost_ = zeros(size(S));
    W_boost_((LL+1):end,(LL+1):end) = W_boost;
    S(S > 0) = 1 + experiment.S_boost_weight * W_boost_(S > 0);
end


%------------
function [distance_to_edge] = distance_to_edge_of_roi(XY_, all_points, unmeasured_points)

XY = XY_(all_points,:);
max_dist_from_center = max( pdist([mean(XY,1); XY]) );
distance_delta = .1;
if size(XY,1) > 2
    % create a voinoi diagram and identify the vertices for each point. 
    [V_poi,C_poi] = voronoin(XY);
    
    % select the vertices with a distance to the points_center that is over
    % 70% the max distance of the points from their mean.
    dist_vert_to_mean = squareform(pdist([mean(XY,1); V_poi]));
    dist_vert_to_mean = dist_vert_to_mean(2:end,1);
    vertex_idx = find( dist_vert_to_mean > .7 * max_dist_from_center );
    points_near_edge = false(size(XY,1),1);
    for i=1:length(C_poi)
        if ~isempty( intersect( C_poi{i}, vertex_idx  ) ); points_near_edge(i) = true; end
    end
    pne = find(points_near_edge);
    pnc = find(~points_near_edge);
    
    % points as the edge are given a distance of .1 from the edge.
    distance_to_edge = zeros( size(XY,1), 1 );
    distance_to_edge(pne) = distance_delta;
    
    % reorder the points: first edge points.
    XY_ordered = XY([ pne ; pnc ],: );
    
    % compute distance to the nearest edge point.
    D = squareform(pdist( XY_ordered ));
    D = D(1:length(pne),(length(pne)+1):end);
    min_dist_to_edge = min(D);
    distance_to_edge(pnc) = min_dist_to_edge + distance_delta;
    k = ismember(all_points, unmeasured_points);
    distance_to_edge = distance_to_edge(k);
else % only 1 point in set
    distance_to_edge = distance_delta * ones(length(unmeasured_points),1);
end

function [spectra, target] = read_observations(observe, sites, bins)
[spectra, target] = observe(sites);
validateattributes(spectra, {'double','single'}, {'real','finite','size',[numel(sites),bins]});
validateattributes(target, {'double','single'}, {'real','finite','vector','numel',numel(sites)});
target = target(:);
